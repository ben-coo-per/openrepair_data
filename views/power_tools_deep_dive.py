"""
Power Tools Deep Dive: specialized view for power tools & drills.
Replaces Charts 11-20, 21-30.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from components.metrics import metric_row
from components.charts import (
    status_donut, horizontal_bar, line_chart, scatter_chart, heatmap,
)
from data.loader import load_main_data, load_powertools_standardized, load_drills
from data.constants import STATUS_COLORS


def _filter_pt_sidebar(df, key_prefix):
    """Lighter sidebar for power tools (no category filter, it's always Power tool)."""
    st.sidebar.header("Filters")
    filtered = df.copy()

    min_date = df['event_date'].min().date()
    max_date = df['event_date'].max().date()
    date_range = st.sidebar.date_input(
        "Date range", value=(min_date, max_date),
        min_value=min_date, max_value=max_date,
        key=f"{key_prefix}_date",
    )
    if len(date_range) == 2:
        start, end = date_range
        filtered = filtered[
            (filtered['event_date'].dt.date >= start)
            & (filtered['event_date'].dt.date <= end)
        ]

    statuses = sorted(df['repair_status'].dropna().unique())
    sel = st.sidebar.multiselect("Repair status", statuses, default=statuses, key=f"{key_prefix}_status")
    if sel:
        filtered = filtered[filtered['repair_status'].isin(sel)]

    countries = sorted(df['country'].dropna().unique())
    sel_c = st.sidebar.multiselect("Country", countries, key=f"{key_prefix}_country")
    if sel_c:
        filtered = filtered[filtered['country'].isin(sel_c)]

    brands = sorted(df['brand'].dropna().unique())
    sel_b = st.sidebar.multiselect("Brand", brands, key=f"{key_prefix}_brand")
    if sel_b:
        filtered = filtered[filtered['brand'].isin(sel_b)]

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Showing **{len(filtered):,}** of {len(df):,} records")
    return filtered


def render(df):
    st.header("Power Tools Deep Dive")

    pt_df = load_powertools_standardized()
    if pt_df is None:
        st.warning(
            "Standardized power tools data not found. "
            "Run `python standardize_data.py` first to generate "
            "`aggregate_data/powertools_standardized.csv`."
        )
        return

    all_df = df
    tool_col = 'standardized_tool_category' if 'standardized_tool_category' in pt_df.columns else 'partner_product_category'

    # --- Sub-view selector ---
    view = st.radio(
        "View", ["Power Tools Overview", "Tool Type Explorer", "Drills Deep Dive"],
        horizontal=True, key="pt_view",
    )

    if view == "Power Tools Overview":
        _render_overview(pt_df, all_df, tool_col)
    elif view == "Tool Type Explorer":
        _render_tool_explorer(pt_df, tool_col)
    else:
        _render_drills(pt_df)


def _render_overview(pt_df, all_df, tool_col):
    filtered = _filter_pt_sidebar(pt_df, "ptov")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    # KPIs
    pt_success = (filtered['repair_status'] == 'Fixed').sum() / len(filtered) * 100
    all_success = (all_df['repair_status'] == 'Fixed').sum() / len(all_df) * 100
    n_tool_types = filtered[tool_col].nunique()

    metric_row([
        {'label': 'Power Tool Repairs', 'value': f'{len(filtered):,}'},
        {'label': 'PT Success Rate', 'value': f'{pt_success:.1f}%'},
        {'label': 'Overall Success Rate', 'value': f'{all_success:.1f}%'},
        {'label': 'Tool Types', 'value': str(n_tool_types)},
    ])
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        fig = status_donut(filtered, title='Power Tool Repair Status')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        top_types = filtered[tool_col].value_counts().head(15).reset_index()
        top_types.columns = ['tool_type', 'count']
        fig = horizontal_bar(top_types, x='count', y='tool_type',
                             title='Top 15 Power Tool Types', text='count')
        fig.update_traces(texttemplate='%{text:,}')
        st.plotly_chart(fig, use_container_width=True)

    # Yearly trend
    yearly = filtered.groupby('year').size().reset_index(name='count')
    fig = line_chart(yearly, x='year', y='count', title='Power Tool Repairs Over Time')
    fig.update_yaxes(title_text='Number of Repairs')
    st.plotly_chart(fig, use_container_width=True)

    st.download_button(
        "Download power tools data as CSV",
        filtered.to_csv(index=False),
        file_name="powertools_filtered.csv",
        mime="text/csv",
    )


def _render_tool_explorer(pt_df, tool_col):
    filtered = _filter_pt_sidebar(pt_df, "ptex")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    min_sample = st.number_input("Min repairs per tool type", 1, 500, 30, key="ptex_min")
    top_n = st.slider("Top N tool types", 5, 30, 15, key="ptex_topn")

    # Success rates by tool type
    type_counts = filtered[tool_col].value_counts()
    valid_types = type_counts[type_counts >= min_sample].head(top_n).index.tolist()

    if not valid_types:
        st.info("No tool types meet the minimum sample size.")
        return

    type_stats = []
    for tt in valid_types:
        subset = filtered[filtered[tool_col] == tt]
        success = (subset['repair_status'] == 'Fixed').sum() / len(subset) * 100
        eol = (subset['repair_status'] == 'End of life').sum() / len(subset) * 100
        type_stats.append({
            'tool_type': tt, 'count': len(subset),
            'success_rate': round(success, 1), 'eol_rate': round(eol, 1),
        })
    type_df = pd.DataFrame(type_stats)

    col1, col2 = st.columns(2)
    with col1:
        fig = horizontal_bar(
            type_df.sort_values('success_rate'), x='success_rate', y='tool_type',
            title='Success Rate by Tool Type', text='success_rate',
        )
        fig.update_traces(texttemplate='%{text:.1f}%')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = horizontal_bar(
            type_df.sort_values('count'), x='count', y='tool_type',
            title='Repair Volume by Tool Type', text='count',
        )
        fig.update_traces(texttemplate='%{text:,}')
        st.plotly_chart(fig, use_container_width=True)

    # Performance matrix scatter
    st.subheader("Performance Matrix")
    fig = scatter_chart(
        type_df, x='success_rate', y='eol_rate', size='count',
        color='count', title='Tool Type Performance (bubble = volume)',
        hover_name='tool_type', text='tool_type',
    )
    fig.update_xaxes(title_text='Success Rate (%)')
    fig.update_yaxes(title_text='End of Life Rate (%)')
    fig.update_traces(textposition='top center', textfont_size=8)
    fig.add_hline(y=type_df['eol_rate'].median(), line_dash='dash', line_color='red', opacity=0.3)
    fig.add_vline(x=type_df['success_rate'].median(), line_dash='dash', line_color='red', opacity=0.3)
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Tool type data table"):
        st.dataframe(type_df.sort_values('count', ascending=False), use_container_width=True, hide_index=True)


def _render_drills(pt_df):
    drills_df = load_drills()
    if drills_df is None or drills_df.empty:
        st.warning("No drill data available.")
        return

    filtered = _filter_pt_sidebar(drills_df, "ptdr")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    all_pt_success = (pt_df['repair_status'] == 'Fixed').sum() / len(pt_df) * 100
    drill_success = (filtered['repair_status'] == 'Fixed').sum() / len(filtered) * 100

    metric_row([
        {'label': 'Drill Repairs', 'value': f'{len(filtered):,}'},
        {'label': 'Drill Success Rate', 'value': f'{drill_success:.1f}%'},
        {'label': 'All PT Success Rate', 'value': f'{all_pt_success:.1f}%'},
        {'label': 'Drill Types', 'value': str(filtered['drill_type'].nunique())},
    ])
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        fig = status_donut(filtered, title='Drill Repair Status')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        dt_counts = filtered['drill_type'].value_counts().reset_index()
        dt_counts.columns = ['drill_type', 'count']
        fig = horizontal_bar(dt_counts, x='count', y='drill_type',
                             title='Drill Types Distribution', text='count')
        fig.update_traces(texttemplate='%{text:,}')
        st.plotly_chart(fig, use_container_width=True)

    # Drill type success rates
    st.subheader("Success by Drill Type")
    dt_stats = []
    for dt in filtered['drill_type'].unique():
        subset = filtered[filtered['drill_type'] == dt]
        if len(subset) >= 20:
            fixed_pct = (subset['repair_status'] == 'Fixed').sum() / len(subset) * 100
            eol_pct = (subset['repair_status'] == 'End of life').sum() / len(subset) * 100
            rep_pct = (subset['repair_status'] == 'Repairable').sum() / len(subset) * 100
            dt_stats.append({
                'drill_type': dt, 'count': len(subset),
                'Fixed': round(fixed_pct, 1),
                'End of life': round(eol_pct, 1),
                'Repairable': round(rep_pct, 1),
            })
    if dt_stats:
        dt_df = pd.DataFrame(dt_stats)
        melted = dt_df.melt(id_vars=['drill_type', 'count'],
                            value_vars=['Fixed', 'End of life', 'Repairable'],
                            var_name='status', value_name='pct')
        fig = px.bar(melted, y='drill_type', x='pct', color='status',
                     orientation='h', barmode='stack',
                     color_discrete_map=STATUS_COLORS,
                     title='Drill Repair Outcomes by Type')
        fig.update_xaxes(title_text='Percentage (%)')
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)

    # Brand vs drill type heatmap
    st.subheader("Brand vs Drill Type")
    brand_data = filtered[filtered['brand'] != 'Unknown']
    top_brands = brand_data['brand'].value_counts().head(10).index.tolist()
    if top_brands:
        pivot = pd.crosstab(
            brand_data[brand_data['brand'].isin(top_brands)]['brand'],
            brand_data[brand_data['brand'].isin(top_brands)]['drill_type'],
        )
        pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).index]
        if not pivot.empty:
            fig = heatmap(pivot, title='Drill Repairs by Brand and Type (Top 10 Brands)')
            st.plotly_chart(fig, use_container_width=True)

    st.download_button(
        "Download drill data as CSV",
        filtered.to_csv(index=False),
        file_name="drills_filtered.csv",
        mime="text/csv",
    )
