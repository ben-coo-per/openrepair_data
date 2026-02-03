"""
Overview page: KPI cards + summary charts.
Replaces Charts 01, 03, 04, 05.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from components.filters import apply_sidebar_filters
from components.metrics import metric_row
from components.charts import status_donut, horizontal_bar, area_chart, line_chart
from data.constants import STATUS_COLORS


def render(df):
    st.header("Overview")

    filtered = apply_sidebar_filters(df, key_prefix="overview")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    # --- KPI row ---
    total = len(filtered)
    fixed = (filtered['repair_status'] == 'Fixed').sum()
    success_rate = fixed / total * 100 if total else 0
    eol = (filtered['repair_status'] == 'End of life').sum()
    eol_rate = eol / total * 100 if total else 0
    n_categories = filtered['product_category'].nunique()
    n_countries = filtered['country'].nunique()

    metric_row([
        {'label': 'Total Repairs', 'value': f'{total:,}'},
        {'label': 'Success Rate', 'value': f'{success_rate:.1f}%'},
        {'label': 'End of Life Rate', 'value': f'{eol_rate:.1f}%'},
        {'label': 'Categories', 'value': str(n_categories)},
        {'label': 'Countries', 'value': str(n_countries)},
    ])

    st.markdown("---")

    # --- Row 1: status donut + top categories ---
    col1, col2 = st.columns(2)

    with col1:
        fig = status_donut(filtered)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        top_n = 15
        top_cats = (
            filtered['product_category']
            .value_counts()
            .head(top_n)
            .reset_index()
        )
        top_cats.columns = ['category', 'count']
        fig = horizontal_bar(
            top_cats, x='count', y='category',
            title=f'Top {top_n} Product Categories',
            text='count',
        )
        st.plotly_chart(fig, use_container_width=True)

    # --- Row 2: yearly trend (stacked area) + success rate line ---
    col3, col4 = st.columns(2)

    with col3:
        yearly = (
            filtered.groupby(['year', 'repair_status'])
            .size()
            .reset_index(name='count')
        )
        fig = area_chart(yearly, x='year', y='count', color='repair_status',
                         title='Repair Volume Over Time by Status')
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        yearly_rate = (
            filtered.groupby('year')
            .apply(lambda g: (g['repair_status'] == 'Fixed').sum() / len(g) * 100)
            .reset_index(name='success_rate')
        )
        yearly_rate.columns = ['year', 'success_rate']
        fig = line_chart(
            yearly_rate, x='year', y='success_rate',
            title='Repair Success Rate Over Time',
            text='success_rate',
        )
        fig.update_traces(texttemplate='%{text:.1f}%')
        fig.update_yaxes(title_text='Success Rate (%)')
        st.plotly_chart(fig, use_container_width=True)

    # --- Download ---
    st.download_button(
        "Download filtered data as CSV",
        filtered.to_csv(index=False),
        file_name="repair_data_filtered.csv",
        mime="text/csv",
    )
