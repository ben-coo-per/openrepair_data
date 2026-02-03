"""
Cached data loading for the Streamlit app.
Uses @st.cache_data to avoid reloading on every interaction.
"""

import pandas as pd
import streamlit as st
from pathlib import Path

from data.constants import BRAND_CASE_OVERRIDES, BRAND_ALIASES, KNOWN_BRANDS


DATA_DIR = Path(__file__).resolve().parent.parent / 'aggregate_data'


def _extract_known_brand(value: str) -> str:
    """If value starts with a known brand + extra text, return just the brand.

    Checks explicit aliases first, then prefix-matches against KNOWN_BRANDS
    (longest first to avoid partial matches like 'black' before 'black & decker').
    """
    low = value.lower()
    # Explicit aliases take priority
    if low in BRAND_ALIASES:
        return BRAND_ALIASES[low]
    # Prefix extraction: longest brand names checked first
    for brand in _BRANDS_BY_LENGTH:
        if low.startswith(brand + ' ') and low != brand:
            return brand  # will be title-cased / override-applied later
    return value


# Pre-sort known brands longest-first for greedy prefix matching
_BRANDS_BY_LENGTH = sorted(KNOWN_BRANDS, key=len, reverse=True)


def normalize_brand(series: pd.Series) -> pd.Series:
    """Normalize brand names: strip, collapse whitespace, extract known brand, title-case, apply overrides."""
    s = series.astype(str)
    s = s.str.strip()
    s = s.str.replace(r'\s+', ' ', regex=True)
    # Extract known brand from entries like "Dyson V6", "Bosch Professional"
    s = s.map(_extract_known_brand)
    # Title-case, then apply overrides for known exceptions
    normed = s.str.title()
    lookup = s.str.lower()
    for key, canonical in BRAND_CASE_OVERRIDES.items():
        normed = normed.where(lookup != key, canonical)
    return normed


@st.cache_data
def load_main_data():
    """Load the main aggregate repair dataset."""
    path = DATA_DIR / 'OpenRepairData_v0.3_aggregate_202507.csv'
    df = pd.read_csv(path)
    df['brand'] = normalize_brand(df['brand'])
    df['event_date'] = pd.to_datetime(df['event_date'])
    df['year'] = df['event_date'].dt.year
    df['month'] = df['event_date'].dt.month
    df['quarter'] = df['event_date'].dt.to_period('Q').astype(str)
    df['year_month'] = df['event_date'].dt.to_period('M').astype(str)
    return df


@st.cache_data
def load_categories():
    """Load the product categories reference table."""
    path = DATA_DIR / 'OpenRepairData_v0.3_Product_Categories.csv'
    return pd.read_csv(path)


@st.cache_data
def load_powertools_standardized():
    """Load the standardized power tools dataset (if available)."""
    path = DATA_DIR / 'powertools_standardized.csv'
    if not path.exists():
        return None
    df = pd.read_csv(path)
    df['event_date'] = pd.to_datetime(df['event_date'])
    df['year'] = df['event_date'].dt.year
    df['month'] = df['event_date'].dt.month
    df['quarter'] = df['event_date'].dt.to_period('Q').astype(str)
    df['year_month'] = df['event_date'].dt.to_period('M').astype(str)
    return df


def identify_drill_type(row):
    """Classify a power tool record into a drill sub-type."""
    text = (
        str(row.get('partner_product_category', '')).lower()
        + ' '
        + str(row.get('extracted_tool_name', '')).lower()
    )
    if 'cordless' in text or 'akku' in text:
        return 'Cordless Drill'
    elif 'hammer' in text or 'schlag' in text or 'percussion' in text:
        return 'Hammer Drill'
    elif 'screw' in text or 'driver' in text or 'schrauber' in text:
        return 'Screwdriver/Drill Driver'
    elif 'impact' in text:
        return 'Impact Drill'
    return 'Standard Drill'


@st.cache_data
def load_drills():
    """Load drill subset from standardized power tools data."""
    pt_df = load_powertools_standardized()
    if pt_df is None:
        return None
    drills = pt_df[pt_df['standardized_tool_category'] == 'Drill'].copy()
    drills['drill_type'] = drills.apply(identify_drill_type, axis=1)
    return drills
