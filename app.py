"""
Open Repair Data Explorer - Streamlit App
Interactive analysis of repair data from the Open Repair Alliance.
"""

import streamlit as st

st.set_page_config(
    page_title="Open Repair Data Explorer",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded",
)

from data.loader import load_main_data, load_categories, load_powertools_standardized
from views import (
    overview,
    category_explorer,
    brand_analysis,
    repair_barriers,
    common_issues,
    trends,
    geographic,
    text_analysis,
    power_tools_deep_dive,
)

PAGES = {
    "Overview": overview,
    "Category Explorer": category_explorer,
    "Brand Analysis": brand_analysis,
    "Repair Barriers": repair_barriers,
    "Common Issues": common_issues,
    "Trends": trends,
    "Geographic": geographic,
    "Text Analysis": text_analysis,
    "Power Tools Deep Dive": power_tools_deep_dive,
}

# --- Sidebar navigation ---
st.sidebar.title("Open Repair Explorer")
page_name = st.sidebar.radio("Navigate", list(PAGES.keys()))

# --- About section ---
st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Data source:** [Open Repair Alliance](https://openrepair.org/open-data/)  \n"
    "License: CC-BY-SA-4.0"
)

# --- Load data once ---
df = load_main_data()

# --- Render selected page ---
PAGES[page_name].render(df)
