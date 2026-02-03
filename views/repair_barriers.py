"""
Repair Barriers page: barrier breakdown + heatmap.
Replaces Charts 02, 10, 16, 25.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from components.filters import apply_sidebar_filters
from components.charts import horizontal_bar, heatmap
from data.constants import STATUS_COLORS


def render(df):
    st.header("Repair Barriers")

    filtered = apply_sidebar_filters(df, key_prefix="barriers")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    eol_data = filtered[filtered['repair_barrier_if_end_of_life'].notna()].copy()

    if eol_data.empty:
        st.info("No barrier data available for current filters.")
        return

    st.caption(f"{len(eol_data):,} records with repair barrier information")

    # --- Overall barrier distribution ---
    st.subheader("Overall Barrier Distribution")
    barriers = eol_data['repair_barrier_if_end_of_life'].value_counts().reset_index()
    barriers.columns = ['barrier', 'count']

    fig = horizontal_bar(
        barriers, x='count', y='barrier',
        title='Most Common Repair Barriers',
        text='count',
    )
    fig.update_traces(texttemplate='%{text:,}')
    st.plotly_chart(fig, use_container_width=True)

    # --- Barrier breakdown by dimension ---
    st.subheader("Barrier Breakdown by Dimension")
    dim_col = st.selectbox(
        "Break down by",
        ['product_category', 'country', 'brand', 'year'],
        key="barriers_dim",
    )
    top_n = st.slider("Top N groups", 5, 20, 10, key="barriers_topn")

    top_groups = eol_data[dim_col].value_counts().head(top_n).index.tolist()
    subset = eol_data[eol_data[dim_col].isin(top_groups)]

    breakdown = (
        subset.groupby([dim_col, 'repair_barrier_if_end_of_life'])
        .size()
        .reset_index(name='count')
    )

    fig = px.bar(
        breakdown, y=dim_col, x='count', color='repair_barrier_if_end_of_life',
        orientation='h', barmode='stack',
        title=f'Repair Barriers by {dim_col.replace("_", " ").title()} (Top {top_n})',
    )
    fig.update_layout(template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)

    # --- Heatmap ---
    st.subheader("Barrier Heatmap")
    pivot = pd.crosstab(
        subset[dim_col], subset['repair_barrier_if_end_of_life']
    )
    if not pivot.empty:
        fig = heatmap(pivot, title=f'Barriers by {dim_col.replace("_", " ").title()}')
        st.plotly_chart(fig, use_container_width=True)

    st.download_button(
        "Download filtered data as CSV",
        filtered.to_csv(index=False),
        file_name="barriers_filtered.csv",
        mime="text/csv",
    )
