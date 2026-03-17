"""
Category Explorer: dynamic groupby with metric selector.
Replaces Charts 01, 03, 06, 08, 09, 10 and power tool equivalents (~12 charts).
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from components.filters import apply_sidebar_filters
from components.charts import horizontal_bar, stacked_bar, apply_defaults
from data.constants import STATUS_COLORS


def render(df):
    st.header("Category Explorer")

    filtered = apply_sidebar_filters(df, key_prefix="catexp")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    # --- Controls ---
    c1, c2, c3, c4 = st.columns(4)

    group_col = c1.selectbox(
        "Group by",
        ['product_category', 'country', 'brand', 'data_provider',
         'repair_barrier_if_end_of_life', 'year'],
        key="catexp_groupby",
    )

    metric = c2.selectbox(
        "Metric",
        ['Count', 'Success Rate (%)', 'End of Life Rate (%)'],
        key="catexp_metric",
    )

    top_n = c3.slider("Top N", 5, 50, 20, key="catexp_topn")

    min_sample = c4.number_input("Min sample size", 1, 1000, 1, key="catexp_minsample")

    show_stacked = st.checkbox("Show stacked status breakdown", value=False, key="catexp_stacked")

    # --- Compute ---
    group_counts = filtered.groupby(group_col).size().reset_index(name='count')
    group_counts = group_counts[group_counts['count'] >= min_sample]

    if group_counts.empty:
        st.info("No groups meet the minimum sample size.")
        return

    if metric == 'Count':
        plot_df = group_counts.nlargest(top_n, 'count')
        x_col, x_label = 'count', 'Number of Repairs'
    elif metric == 'Success Rate (%)':
        rates = (
            filtered.groupby(group_col)['repair_status']
            .apply(lambda s: (s == 'Fixed').sum() / len(s) * 100)
            .reset_index(name='success_rate')
        )
        plot_df = group_counts.merge(rates, on=group_col)
        plot_df = plot_df.nlargest(top_n, 'count')
        plot_df = plot_df.sort_values('success_rate', ascending=True)
        x_col, x_label = 'success_rate', 'Success Rate (%)'
    else:
        rates = (
            filtered.groupby(group_col)['repair_status']
            .apply(lambda s: (s == 'End of life').sum() / len(s) * 100)
            .reset_index(name='eol_rate')
        )
        plot_df = group_counts.merge(rates, on=group_col)
        plot_df = plot_df.nlargest(top_n, 'count')
        plot_df = plot_df.sort_values('eol_rate', ascending=True)
        x_col, x_label = 'eol_rate', 'End of Life Rate (%)'

    title = f'{x_label} by {group_col.replace("_", " ").title()} (Top {top_n})'

    if show_stacked:
        # Stacked horizontal bar with counts split by repair status
        top_values = plot_df[group_col].tolist()
        stacked_data = (
            filtered[filtered[group_col].isin(top_values)]
            .groupby([group_col, 'repair_status'])
            .size()
            .reset_index(name='count')
        )
        # Sort by total repairs descending (largest at top)
        totals = stacked_data.groupby(group_col)['count'].sum().sort_values(ascending=True)
        fig = px.bar(
            stacked_data, y=group_col, x='count', color='repair_status',
            orientation='h', title=title,
            color_discrete_map=STATUS_COLORS,
            labels={'count': 'Number of Repairs'},
        )
        apply_defaults(fig)
        fig.update_layout(
            barmode='stack',
            yaxis=dict(categoryorder='array', categoryarray=totals.index.tolist()),
        )
    else:
        fig = horizontal_bar(
            plot_df, x=x_col, y=group_col, title=title,
            text=x_col,
        )
        if '%' in x_label:
            fig.update_traces(texttemplate='%{text:.1f}%')
        else:
            fig.update_traces(texttemplate='%{text:,}')

    st.plotly_chart(fig, use_container_width=True)

    # --- Data table ---
    with st.expander("Show data table"):
        st.dataframe(plot_df, use_container_width=True)

    st.download_button(
        "Download filtered data as CSV",
        filtered.to_csv(index=False),
        file_name="category_explorer_filtered.csv",
        mime="text/csv",
    )
