"""
Text Analysis page: word clouds + keyword comparison.
Replaces Charts 31, 32, 33.
"""

import streamlit as st
import pandas as pd
import re
from collections import Counter
from io import BytesIO

from components.filters import apply_sidebar_filters
from components.charts import horizontal_bar
from data.constants import STOPWORDS, COMPONENT_KEYWORDS
from data.loader import load_powertools_standardized, load_drills

try:
    from wordcloud import WordCloud
    HAS_WORDCLOUD = True
except ImportError:
    HAS_WORDCLOUD = False


def _clean_text(text):
    """Clean repair text for analysis."""
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = text.replace('&gt;&gt;', ' ').replace('&gt;', ' ')
    text = text.replace('&lt;', ' ').replace('&amp;', ' ')
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\d+', '', text)
    words = [w for w in text.split() if len(w) >= 3 and w not in STOPWORDS]
    return ' '.join(words)


def _extract_keywords(series, top_n=20):
    all_text = ' '.join(series.dropna().apply(_clean_text))
    if not all_text.strip():
        return []
    freq = Counter(all_text.split())
    freq = {w: c for w, c in freq.items() if w not in STOPWORDS and len(w) >= 3}
    return Counter(freq).most_common(top_n)


def _render_wordcloud(text, colormap='viridis'):
    if not HAS_WORDCLOUD:
        st.info("Install `wordcloud` package for word cloud visualizations.")
        return
    if not text.strip():
        st.info("No text data available.")
        return
    wc = WordCloud(
        width=800, height=400, background_color='white',
        colormap=colormap, stopwords=STOPWORDS,
        max_words=100, relative_scaling=0.5, min_font_size=10,
    ).generate(text)
    buf = BytesIO()
    wc.to_image().save(buf, format='PNG')
    st.image(buf.getvalue(), use_container_width=True)


def render(df):
    st.header("Text Analysis")

    # Use drills data if available (has problem_english), else fall back to main df
    drills_df = load_drills()
    pt_df = load_powertools_standardized()

    data_source = st.radio(
        "Data source",
        ["All repairs (problem field)", "Power tools (translated)", "Drills (translated)"],
        key="text_source",
    )

    if data_source == "Drills (translated)" and drills_df is not None:
        working_df = drills_df
        text_col = 'problem_english' if 'problem_english' in drills_df.columns else 'problem'
    elif data_source == "Power tools (translated)" and pt_df is not None:
        working_df = pt_df
        text_col = 'problem_english' if 'problem_english' in pt_df.columns else 'problem'
    else:
        working_df = df
        text_col = 'problem'

    if text_col not in working_df.columns:
        st.warning(f"Column '{text_col}' not found in dataset.")
        return

    has_text = working_df[text_col].notna().sum()
    st.caption(f"{has_text:,} records with text data")

    # --- Word clouds by status ---
    st.subheader("Word Clouds by Repair Status")

    status_colormap = {
        'All': 'viridis',
        'Fixed': 'Greens',
        'End of life': 'Reds',
        'Repairable': 'Oranges',
    }

    tabs = st.tabs(list(status_colormap.keys()))
    for tab, (status, cmap) in zip(tabs, status_colormap.items()):
        with tab:
            if status == 'All':
                subset = working_df
            else:
                subset = working_df[working_df['repair_status'] == status]
            text = ' '.join(subset[text_col].dropna().apply(_clean_text))
            _render_wordcloud(text, cmap)

    # --- Keyword comparison: Fixed vs EOL ---
    st.subheader("Top Terms: Fixed vs End of Life")
    col1, col2 = st.columns(2)

    with col1:
        fixed_kw = _extract_keywords(
            working_df[working_df['repair_status'] == 'Fixed'][text_col]
        )
        if fixed_kw:
            kw_df = pd.DataFrame(fixed_kw, columns=['word', 'count'])
            fig = horizontal_bar(kw_df, x='count', y='word',
                                 title='Top Terms in Fixed Repairs', text='count')
            fig.update_traces(marker_color='#539973', texttemplate='%{text:,}')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No keyword data for Fixed repairs.")

    with col2:
        eol_kw = _extract_keywords(
            working_df[working_df['repair_status'] == 'End of life'][text_col]
        )
        if eol_kw:
            kw_df = pd.DataFrame(eol_kw, columns=['word', 'count'])
            fig = horizontal_bar(kw_df, x='count', y='word',
                                 title='Top Terms in Failed Repairs', text='count')
            fig.update_traces(marker_color='#D95032', texttemplate='%{text:,}')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No keyword data for End of life repairs.")

    # --- Component analysis ---
    st.subheader("Component Analysis")
    comp_stats = []
    for component, keywords in COMPONENT_KEYWORDS.items():
        pattern = '|'.join(keywords)
        matches = working_df[working_df[text_col].str.contains(pattern, case=False, na=False)]
        if len(matches) > 0:
            success_rate = (matches['repair_status'] == 'Fixed').sum() / len(matches) * 100
            comp_stats.append({
                'component': component,
                'cases': len(matches),
                'success_rate': round(success_rate, 1),
            })

    if comp_stats:
        comp_df = pd.DataFrame(comp_stats)
        col1, col2 = st.columns(2)
        with col1:
            fig = horizontal_bar(comp_df, x='cases', y='component',
                                 title='Mentions by Component', text='cases')
            fig.update_traces(texttemplate='%{text:,}')
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            fig = horizontal_bar(comp_df, x='success_rate', y='component',
                                 title='Success Rate by Component', text='success_rate')
            fig.update_traces(texttemplate='%{text:.1f}%')
            fig.update_xaxes(title_text='Success Rate (%)')
            st.plotly_chart(fig, use_container_width=True)

    st.download_button(
        "Download data as CSV",
        working_df.to_csv(index=False),
        file_name="text_analysis_data.csv",
        mime="text/csv",
    )
