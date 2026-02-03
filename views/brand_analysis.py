"""
Brand Analysis page: volume, success rate, scatter.
Replaces Charts 08, 09, 13, 14, 23.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from components.filters import apply_sidebar_filters
from components.charts import horizontal_bar, scatter_chart
from data.constants import STATUS_COLORS


def render(df):
    st.header("Brand Analysis")

    filtered = apply_sidebar_filters(df, key_prefix="brand")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    # Filter out unknown brands
    brand_df = filtered[filtered['brand'].notna() & (filtered['brand'] != 'Unknown')].copy()

    if brand_df.empty:
        st.info("No known brands in filtered data.")
        return

    # --- Controls ---
    c1, c2 = st.columns(2)
    top_n = c1.slider("Top N brands", 5, 50, 20, key="brand_topn")
    min_repairs = c2.number_input("Min repairs per brand", 1, 500, 50, key="brand_min")

    # Compute brand stats
    brand_stats = (
        brand_df.groupby('brand')
        .agg(
            count=('repair_status', 'size'),
            fixed=('repair_status', lambda s: (s == 'Fixed').sum()),
            eol=('repair_status', lambda s: (s == 'End of life').sum()),
        )
        .reset_index()
    )
    brand_stats['success_rate'] = brand_stats['fixed'] / brand_stats['count'] * 100
    brand_stats['eol_rate'] = brand_stats['eol'] / brand_stats['count'] * 100
    brand_stats = brand_stats[brand_stats['count'] >= min_repairs]

    if brand_stats.empty:
        st.info("No brands meet the minimum repair threshold.")
        return

    top_brands = brand_stats.nlargest(top_n, 'count')

    # --- Stacked bar: volume broken down by repair status ---
    status_counts = (
        brand_df[brand_df['brand'].isin(top_brands['brand'])]
        .groupby(['brand', 'repair_status'])
        .size()
        .reset_index(name='count')
    )
    # Sort brands by total count descending
    brand_order = top_brands.sort_values('count', ascending=True)['brand'].tolist()
    status_counts['brand'] = pd.Categorical(status_counts['brand'], categories=brand_order, ordered=True)

    fig = px.bar(
        status_counts, x='count', y='brand', color='repair_status',
        orientation='h', barmode='stack',
        color_discrete_map=STATUS_COLORS,
        title=f'Top {top_n} Brands by Repair Volume & Outcome (min {min_repairs})',
        labels={'count': 'Repairs', 'brand': 'Brand', 'repair_status': 'Status'},
    )
    fig.update_layout(template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)

    # --- Bubble scatter: success rate vs EOL rate (size = volume) ---
    st.subheader("Brand Performance Matrix")
    fig = scatter_chart(
        top_brands, x='success_rate', y='eol_rate', size='count',
        color='count', title='Success Rate vs End of Life Rate (bubble size = volume)',
        hover_name='brand', text='brand',
    )
    fig.update_xaxes(title_text='Success Rate (%)')
    fig.update_yaxes(title_text='End of Life Rate (%)')
    fig.update_traces(textposition='top center', textfont_size=9)
    # Median lines
    fig.add_hline(y=top_brands['eol_rate'].median(), line_dash='dash',
                  line_color='red', opacity=0.3)
    fig.add_vline(x=top_brands['success_rate'].median(), line_dash='dash',
                  line_color='red', opacity=0.3)
    st.plotly_chart(fig, use_container_width=True)

    # --- Comparison table ---
    with st.expander("Brand comparison table"):
        display = top_brands[['brand', 'count', 'success_rate', 'eol_rate']].copy()
        display.columns = ['Brand', 'Repairs', 'Success Rate (%)', 'EOL Rate (%)']
        display = display.sort_values('Repairs', ascending=False)
        st.dataframe(display, use_container_width=True, hide_index=True)

    st.download_button(
        "Download filtered data as CSV",
        filtered.to_csv(index=False),
        file_name="brand_analysis_filtered.csv",
        mime="text/csv",
    )
