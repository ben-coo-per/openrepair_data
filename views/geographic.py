"""
Geographic page: country volume + success rate analysis.
Replaces Charts 06, 18, 26.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from components.filters import apply_sidebar_filters
from components.charts import horizontal_bar, apply_defaults
from data.constants import STATUS_COLORS


def render(df):
    st.header("Geographic Analysis")

    filtered = apply_sidebar_filters(df, key_prefix="geo")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    top_n = st.slider("Top N countries", 5, 30, 15, key="geo_topn")
    min_sample = st.number_input("Min repairs per country", 1, 1000, 1, key="geo_minsample")

    country_counts = filtered['country'].value_counts().reset_index()
    country_counts.columns = ['country', 'count']
    country_counts = country_counts[country_counts['count'] >= min_sample].head(top_n)

    if country_counts.empty:
        st.info("No countries meet the minimum sample size.")
        return

    top_countries = country_counts['country'].tolist()

    # Success rate per country
    country_success = (
        filtered[filtered['country'].isin(top_countries)]
        .groupby('country')['repair_status']
        .apply(lambda s: (s == 'Fixed').sum() / len(s) * 100)
        .reset_index(name='success_rate')
    )
    country_df = country_counts.merge(country_success, on='country')

    # --- Volume + success side by side ---
    col1, col2 = st.columns(2)
    with col1:
        fig = horizontal_bar(
            country_df.sort_values('count'), x='count', y='country',
            title=f'Top {top_n} Countries by Repair Volume',
            text='count',
        )
        fig.update_traces(texttemplate='%{text:,}')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = horizontal_bar(
            country_df.sort_values('success_rate'), x='success_rate', y='country',
            title=f'Repair Success Rate by Country',
            text='success_rate',
        )
        fig.update_traces(texttemplate='%{text:.1f}%')
        fig.update_xaxes(title_text='Success Rate (%)')
        st.plotly_chart(fig, use_container_width=True)

    # --- Optional choropleth ---
    st.subheader("Choropleth Map")
    map_metric = st.selectbox("Map metric", ['count', 'success_rate'], key="geo_mapmetric")
    fig = px.choropleth(
        country_df, locations='country', locationmode='ISO-3',
        color=map_metric,
        color_continuous_scale='Viridis',
        title=f'{"Repair Volume" if map_metric == "count" else "Success Rate"} by Country',
    )
    apply_defaults(fig)
    fig.update_layout(margin=dict(l=0, r=0, t=50, b=0))  # map needs edge-to-edge width
    st.plotly_chart(fig, use_container_width=True)

    # --- Data table ---
    with st.expander("Show data table"):
        st.dataframe(country_df, use_container_width=True)

    st.download_button(
        "Download filtered data as CSV",
        filtered.to_csv(index=False),
        file_name="geographic_filtered.csv",
        mime="text/csv",
    )
