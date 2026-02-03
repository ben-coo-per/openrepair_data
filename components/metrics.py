"""
KPI metric card helpers.
"""

import streamlit as st


def metric_row(metrics):
    """
    Render a row of KPI metric cards.

    Parameters
    ----------
    metrics : list[dict]
        Each dict has keys: label, value, and optionally delta.
    """
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        col.metric(label=m['label'], value=m['value'], delta=m.get('delta'))
