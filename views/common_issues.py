"""
Common Issues page: charts showing the most frequent problems arising from repair items.
Extracts issue categories from the free-text `problem` field and visualizes patterns.
"""

import streamlit as st
import pandas as pd
import re
from collections import Counter

from components.filters import apply_sidebar_filters
from components.charts import horizontal_bar, stacked_bar, heatmap, line_chart
from data.constants import STATUS_COLORS, STOPWORDS


# ---------------------------------------------------------------------------
# Issue taxonomy – maps keyword groups to human-readable issue labels.
# Order matters: first match wins, so more specific patterns come first.
# ---------------------------------------------------------------------------
ISSUE_CATEGORIES = {
    'Battery / Charging': [
        'battery', 'batteries', 'akku', 'batterie', 'batterij',
        'charging', 'charger', 'charge', 'charges', 'laden', 'lädt',
        'ladegerät', 'chargeur', 'oplader', 'opgeladen',
    ],
    'Power Supply / Electrical': [
        'power supply', 'power cord', 'power cable', 'plug', 'fuse',
        'stecker', 'sicherung', 'netzstecker', 'netzkabel', 'strom',
        'voltage', 'prise', 'fusible', 'alimentation',
        'stroomkabel', 'stekker',
    ],
    'Motor Failure': [
        'motor', 'moteur', 'brushes', 'carbon brushes',
        'kohlebürsten', 'bürsten', 'armature', 'rotor', 'stator',
    ],
    'Switch / Button Defect': [
        'switch', 'button', 'knob', 'schalter', 'taste', 'taster',
        'knopf', 'interrupteur', 'bouton', 'schakelaar', 'knop',
    ],
    'Cable / Wiring': [
        'cable', 'wire', 'wiring', 'kabel', 'leitung', 'draht',
        'câble', 'fil', 'snoer', 'connector', 'connection',
        'anschluss', 'verbindung', 'wackelkontakt', 'loose contact',
        'soldering', 'solder', 'löten', 'gelötet', 'soudure',
    ],
    'PCB / Electronics': [
        'circuit', 'pcb', 'board', 'capacitor', 'transistor', 'resistor',
        'platine', 'leiterplatte', 'kondensator', 'elektronik',
        'electronics', 'électronique', 'chip', 'ic', 'diode',
    ],
    'Mechanical Wear': [
        'worn', 'wear', 'abgenutzt', 'verschleiß', 'usure', 'usé',
        'broken', 'cracked', 'snapped', 'gebrochen', 'gerissen',
        'cassé', 'fissuré', 'kapot', 'gebroken',
    ],
    'Gears / Gearbox': [
        'gear', 'gears', 'gearbox', 'getriebe', 'zahnrad', 'zahnräder',
        'engrenage', 'tandwiel',
    ],
    'Overheating': [
        'overheat', 'overheating', 'hot', 'heat', 'burn', 'burning',
        'überhitz', 'heiß', 'surchauffe', 'chaud', 'brûlé',
        'oververhit', 'warm',
    ],
    'Display / Screen': [
        'display', 'screen', 'lcd', 'led', 'pixel', 'backlight',
        'bildschirm', 'anzeige', 'écran', 'affichage', 'scherm',
    ],
    'Noise / Vibration': [
        'noise', 'noisy', 'loud', 'vibrat', 'rattle', 'squeak',
        'geräusch', 'laut', 'bruit', 'vibration', 'geluid', 'trilling',
    ],
    'Blockage / Clogging': [
        'clog', 'clogged', 'blocked', 'blockage', 'jam', 'jammed',
        'verstopft', 'blockiert', 'klemmt', 'bouché', 'bloqué', 'coincé',
        'verstopt', 'geblokkeerd',
    ],
    'Rust / Corrosion': [
        'rust', 'corrosion', 'corroded', 'oxidation',
        'rost', 'korrosion', 'rouille', 'oxydation', 'roest',
    ],
    'Leak / Water Damage': [
        'leak', 'leaking', 'leaks', 'water damage', 'moisture',
        'leck', 'undicht', 'feucht', 'fuite', 'humidité', 'lek', 'vocht',
    ],
    'Software / Firmware': [
        'software', 'firmware', 'update', 'reset', 'boot', 'freeze',
        'frozen', 'crash', 'hang', 'stuck',
    ],
    'Spare Parts Unavailable': [
        'spare part', 'spare parts', 'no parts', 'parts not available',
        'ersatzteil', 'nicht verfügbar', 'nicht erhältlich',
        'pièce de rechange', 'indisponible',
    ],
    'Belt / Drive': [
        'belt', 'drive belt', 'riemen', 'antriebsriemen',
        'courroie', 'riem', 'aandrijfriem',
    ],
    'Thermostat / Sensor': [
        'thermostat', 'sensor', 'temperature', 'probe',
        'fühler', 'temperaturfühler', 'sonde', 'capteur',
    ],
}

# Pre-compile a single regex per category for speed
_CATEGORY_PATTERNS = {
    cat: re.compile(r'\b(?:' + '|'.join(re.escape(k) for k in kws) + r')', re.IGNORECASE)
    for cat, kws in ISSUE_CATEGORIES.items()
}


def _classify_issues(text):
    """Return a list of matched issue categories for a single problem text."""
    if pd.isna(text) or not str(text).strip():
        return []
    text = str(text).lower()
    return [cat for cat, pat in _CATEGORY_PATTERNS.items() if pat.search(text)]


def _build_issue_df(df, text_col='problem'):
    """Expand each row into one row per matched issue category."""
    records = []
    for idx, row in df.iterrows():
        cats = _classify_issues(row.get(text_col, ''))
        for cat in cats:
            records.append({'_orig_idx': idx, 'issue_category': cat})
    if not records:
        return pd.DataFrame()
    issue_map = pd.DataFrame(records)
    return issue_map.merge(df, left_on='_orig_idx', right_index=True, how='left')


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------
def render(df):
    st.header("Common Issues")
    st.caption(
        "Identifies the most frequent problem types mentioned in repair descriptions, "
        "using keyword-based classification of the free-text *problem* field."
    )

    filtered = apply_sidebar_filters(df, key_prefix="issues")

    if filtered.empty:
        st.warning("No data matches the current filters.")
        return

    # Only rows with text
    has_text = filtered[filtered['problem'].notna() & (filtered['problem'].str.strip() != '')]
    if has_text.empty:
        st.info("No problem descriptions available for the current filters.")
        return

    st.caption(f"{len(has_text):,} records with problem descriptions (of {len(filtered):,} filtered)")

    # Build the exploded issue dataframe (cached per session via st.cache_data would
    # be tricky with mutable filters, so we just compute – it's fast enough).
    issue_df = _build_issue_df(has_text, text_col='problem')

    if issue_df.empty:
        st.info("Could not classify any issues from the current data. Try broadening filters.")
        return

    # ------------------------------------------------------------------
    # 1. Top issue categories (overall)
    # ------------------------------------------------------------------
    st.subheader("Most Common Issue Types")

    issue_counts = (
        issue_df['issue_category']
        .value_counts()
        .reset_index()
    )
    issue_counts.columns = ['issue', 'count']

    fig = horizontal_bar(issue_counts, x='count', y='issue',
                         title='Issue Frequency Across All Repairs', text='count')
    fig.update_traces(marker_color='#3498db', texttemplate='%{text:,}')
    st.plotly_chart(fig, use_container_width=True)

    # ------------------------------------------------------------------
    # 2. Issue types by repair outcome
    # ------------------------------------------------------------------
    st.subheader("Issues by Repair Outcome")

    outcome = (
        issue_df.groupby(['issue_category', 'repair_status'])
        .size()
        .reset_index(name='count')
    )
    # Order issues by total count
    order = issue_counts['issue'].tolist()
    outcome['issue_category'] = pd.Categorical(outcome['issue_category'], categories=order, ordered=True)
    outcome = outcome.sort_values('issue_category')

    fig = stacked_bar(
        outcome, x='count', y='issue_category', color='repair_status',
        title='Repair Outcome by Issue Type',
        orientation='h', barmode='stack',
    )
    fig.update_layout(yaxis=dict(autorange='reversed'))
    st.plotly_chart(fig, use_container_width=True)

    # ------------------------------------------------------------------
    # 3. Fix success rate per issue
    # ------------------------------------------------------------------
    st.subheader("Fix Success Rate by Issue Type")

    success = (
        issue_df.groupby('issue_category')
        .apply(lambda g: pd.Series({
            'total': len(g),
            'fixed': (g['repair_status'] == 'Fixed').sum(),
        }))
        .reset_index()
    )
    success['fix_rate'] = (success['fixed'] / success['total'] * 100).round(1)
    success = success.sort_values('fix_rate', ascending=True)

    fig = horizontal_bar(success, x='fix_rate', y='issue_category',
                         title='Fix Success Rate (%)', text='fix_rate')
    fig.update_traces(texttemplate='%{text:.1f}%', marker_color='#539973')
    fig.update_xaxes(title_text='Fix Rate (%)', range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)

    # ------------------------------------------------------------------
    # 4. Issues by product category (top N heatmap)
    # ------------------------------------------------------------------
    st.subheader("Issues by Product Category")

    top_n = st.slider("Top N product categories", 5, 25, 10, key="issues_topn")

    top_cats = has_text['product_category'].value_counts().head(top_n).index.tolist()
    subset = issue_df[issue_df['product_category'].isin(top_cats)]

    pivot = pd.crosstab(subset['product_category'], subset['issue_category'])
    # Reorder columns by overall frequency
    col_order = [c for c in order if c in pivot.columns]
    pivot = pivot[col_order]

    if not pivot.empty:
        fig = heatmap(pivot, title=f'Issue Frequency by Product Category (Top {top_n})')
        fig.update_layout(height=max(400, top_n * 35))
        st.plotly_chart(fig, use_container_width=True)

    # ------------------------------------------------------------------
    # 5. Issue trends over time
    # ------------------------------------------------------------------
    st.subheader("Issue Trends Over Time")

    top_issues_for_trend = st.multiselect(
        "Select issues to plot",
        options=order,
        default=order[:5],
        key="issues_trend_select",
    )

    if top_issues_for_trend:
        trend_sub = issue_df[issue_df['issue_category'].isin(top_issues_for_trend)].copy()
        if 'year' in trend_sub.columns:
            trend = (
                trend_sub.groupby(['year', 'issue_category'])
                .size()
                .reset_index(name='count')
            )
            fig = line_chart(trend, x='year', y='count',
                             title='Issue Volume by Year', color='issue_category')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Year column not available for trend analysis.")

    # ------------------------------------------------------------------
    # 6. Drill-down: selected issue detail
    # ------------------------------------------------------------------
    st.subheader("Issue Deep Dive")

    selected_issue = st.selectbox("Select an issue type", options=order, key="issues_drilldown")

    drill = issue_df[issue_df['issue_category'] == selected_issue]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Mentions", f"{len(drill):,}")
    fix_pct = (drill['repair_status'] == 'Fixed').mean() * 100
    col2.metric("Fix Rate", f"{fix_pct:.1f}%")
    eol_pct = (drill['repair_status'] == 'End of life').mean() * 100
    col3.metric("End of Life Rate", f"{eol_pct:.1f}%")

    dcol1, dcol2 = st.columns(2)

    with dcol1:
        top_brands = drill['brand'].value_counts().head(10).reset_index()
        top_brands.columns = ['brand', 'count']
        if not top_brands.empty:
            fig = horizontal_bar(top_brands, x='count', y='brand',
                                 title=f'Top Brands – {selected_issue}', text='count')
            fig.update_traces(texttemplate='%{text:,}')
            st.plotly_chart(fig, use_container_width=True)

    with dcol2:
        top_products = drill['product_category'].value_counts().head(10).reset_index()
        top_products.columns = ['category', 'count']
        if not top_products.empty:
            fig = horizontal_bar(top_products, x='count', y='category',
                                 title=f'Top Product Categories – {selected_issue}', text='count')
            fig.update_traces(texttemplate='%{text:,}')
            st.plotly_chart(fig, use_container_width=True)

    # Sample problem descriptions for the selected issue
    with st.expander(f"Sample problem descriptions for **{selected_issue}**"):
        samples = drill['problem'].dropna().sample(min(20, len(drill)), random_state=42)
        for i, txt in enumerate(samples, 1):
            st.markdown(f"**{i}.** {txt[:300]}")

    # ------------------------------------------------------------------
    # Download
    # ------------------------------------------------------------------
    st.download_button(
        "Download issue-classified data as CSV",
        issue_df[['issue_category', 'id', 'product_category', 'brand', 'repair_status',
                   'country', 'event_date', 'problem']].to_csv(index=False),
        file_name="common_issues_classified.csv",
        mime="text/csv",
    )
