"""
Reusable standardization functions extracted from standardize_data.py.
Used by the Streamlit app for display/labeling (not for runtime translation).
"""

import pandas as pd
from data.constants import TOOL_TRANSLATIONS, STANDARD_CATEGORIES


def translate_tool_name(text):
    """Translate common foreign tool names to English using the dictionary."""
    if pd.isna(text):
        return text
    text_lower = text.lower()
    for foreign, english in TOOL_TRANSLATIONS.items():
        if foreign in text_lower:
            return english
    return text


def extract_tool_name(category_text):
    """Extract the actual tool name from a partner_product_category string."""
    if pd.isna(category_text):
        return None
    if '~' in category_text:
        tool_name = category_text.split('~')[-1].strip()
    else:
        tool_name = category_text.strip()
    return translate_tool_name(tool_name).lower()


def standardize_category(tool_name, threshold=80):
    """Map a tool name to a standardized category using substring + fuzzy matching."""
    if pd.isna(tool_name) or tool_name is None:
        return 'Unknown'

    tool_lower = tool_name.lower()

    # Exact substring match
    for cat, variations in STANDARD_CATEGORIES.items():
        for v in variations:
            if v in tool_lower or tool_lower in v:
                return cat.replace('_', ' ').title()

    # Fuzzy matching (only if fuzzywuzzy is available)
    try:
        from fuzzywuzzy import fuzz
        best_score = 0
        best_cat = None
        for cat, variations in STANDARD_CATEGORIES.items():
            for v in variations:
                score = fuzz.ratio(tool_lower, v)
                if score > best_score:
                    best_score = score
                    best_cat = cat
        if best_score >= threshold:
            return best_cat.replace('_', ' ').title()
    except ImportError:
        pass

    return 'Other Power Tool'
