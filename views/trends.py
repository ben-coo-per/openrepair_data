"""
Trends page: time-series with granularity control.
Replaces Charts 04, 05, 19, 27.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from components.filters import apply_sidebar_filters
from components.charts import area_chart, line_chart
from data.constants import STATUS_COLORS


def render(df):
    st.header("Trends")

    filtered = apply_sidebar_filters(df, key_prefix="trends")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    # --- Controls ---
    c1, c2 = st.columns(2)
    granularity = c1.selectbox("Granularity", ['Year', 'Quarter', 'Month'], key="trends_gran")
    chart_type = c2.selectbox("Chart type", ['Stacked Area', 'Line'], key="trends_ctype")

    period_col_map = {'Year': 'year', 'Quarter': 'quarter', 'Month': 'year_month'}
    period_col = period_col_map[granularity]

    # --- Volume by status ---
    st.subheader("Repair Volume by Status")
    vol = (
        filtered.groupby([period_col, 'repair_status'])
        .size()
        .reset_index(name='count')
    )
    vol = vol.sort_values(period_col)

    if chart_type == 'Stacked Area':
        fig = area_chart(vol, x=period_col, y='count', color='repair_status',
                         title=f'Repair Volume by {granularity}')
    else:
        fig = line_chart(vol, x=period_col, y='count', color='repair_status',
                         title=f'Repair Volume by {granularity}')
    fig.update_xaxes(title_text=granularity)
    fig.update_yaxes(title_text='Number of Repairs')
    st.plotly_chart(fig, use_container_width=True)

    # --- Success rate trend ---
    st.subheader("Success Rate Trend")
    rate = (
        filtered.groupby(period_col)
        .apply(lambda g: (g['repair_status'] == 'Fixed').sum() / len(g) * 100)
        .reset_index(name='success_rate')
    )
    rate.columns = [period_col, 'success_rate']
    rate = rate.sort_values(period_col)

    fig = line_chart(rate, x=period_col, y='success_rate',
                     title=f'Success Rate by {granularity}',
                     text='success_rate')
    fig.update_traces(texttemplate='%{text:.1f}%')
    fig.update_yaxes(title_text='Success Rate (%)', range=[0, 100])
    fig.update_xaxes(title_text=granularity)
    st.plotly_chart(fig, use_container_width=True)

    # --- Multi-category comparison ---
    st.subheader("Category Comparison Over Time")
    top_cats = filtered['product_category'].value_counts().head(10).index.tolist()
    sel_cats = st.multiselect(
        "Select categories to compare",
        sorted(filtered['product_category'].dropna().unique()),
        default=top_cats[:5],
        key="trends_cats",
    )
    if sel_cats:
        cat_data = filtered[filtered['product_category'].isin(sel_cats)]
        cat_trend = (
            cat_data.groupby([period_col, 'product_category'])
            .apply(lambda g: (g['repair_status'] == 'Fixed').sum() / len(g) * 100)
            .reset_index(name='success_rate')
        )
        cat_trend.columns = [period_col, 'product_category', 'success_rate']
        cat_trend = cat_trend.sort_values(period_col)

        fig = line_chart(cat_trend, x=period_col, y='success_rate',
                         color='product_category',
                         title='Success Rate by Category Over Time')
        fig.update_yaxes(title_text='Success Rate (%)')
        fig.update_xaxes(title_text=granularity)
        st.plotly_chart(fig, use_container_width=True)

    st.download_button(
        "Download filtered data as CSV",
        filtered.to_csv(index=False),
        file_name="trends_filtered.csv",
        mime="text/csv",
    )
