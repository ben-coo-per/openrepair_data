"""
Sidebar filter widgets. Returns a filtered copy of the dataframe.
"""

import streamlit as st
import pandas as pd


def apply_sidebar_filters(df, key_prefix="main"):
    """
    Render sidebar filter widgets and return the filtered dataframe.

    Parameters
    ----------
    df : pd.DataFrame
        The full (unfiltered) dataframe.
    key_prefix : str
        Unique prefix for widget keys so multiple pages don't collide.

    Returns
    -------
    pd.DataFrame
        Filtered copy of df.
    """
    st.sidebar.header("Filters")

    filtered = df.copy()

    # --- Date range ---
    min_date = df['event_date'].min().date()
    max_date = df['event_date'].max().date()
    date_range = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key=f"{key_prefix}_date",
    )
    if len(date_range) == 2:
        start, end = date_range
        filtered = filtered[
            (filtered['event_date'].dt.date >= start)
            & (filtered['event_date'].dt.date <= end)
        ]

    # --- Repair status ---
    statuses = sorted(df['repair_status'].dropna().unique())
    sel_status = st.sidebar.multiselect(
        "Repair status", statuses, default=statuses, key=f"{key_prefix}_status"
    )
    if sel_status:
        filtered = filtered[filtered['repair_status'].isin(sel_status)]

    # --- Product category ---
    categories = sorted(df['product_category'].dropna().unique())
    sel_cat = st.sidebar.multiselect(
        "Product category", categories, key=f"{key_prefix}_cat"
    )
    if sel_cat:
        filtered = filtered[filtered['product_category'].isin(sel_cat)]

    # --- Country ---
    countries = sorted(df['country'].dropna().unique())
    sel_country = st.sidebar.multiselect(
        "Country", countries, key=f"{key_prefix}_country"
    )
    if sel_country:
        filtered = filtered[filtered['country'].isin(sel_country)]

    # --- Brand ---
    brands = sorted(df['brand'].dropna().unique())
    sel_brand = st.sidebar.multiselect(
        "Brand", brands, key=f"{key_prefix}_brand"
    )
    if sel_brand:
        filtered = filtered[filtered['brand'].isin(sel_brand)]

    # --- Data provider ---
    providers = sorted(df['data_provider'].dropna().unique())
    sel_provider = st.sidebar.multiselect(
        "Data provider", providers, key=f"{key_prefix}_provider"
    )
    if sel_provider:
        filtered = filtered[filtered['data_provider'].isin(sel_provider)]

    # --- Show filter summary ---
    st.sidebar.markdown("---")
    st.sidebar.caption(f"Showing **{len(filtered):,}** of {len(df):,} records")

    return filtered
