"""
Thin Plotly wrappers for consistent styling across pages.
"""

import plotly.express as px
import plotly.graph_objects as go

from data.constants import STATUS_COLORS, STATUS_COLOR_LIST, CATEGORY_COLORS


_LAYOUT_DEFAULTS = dict(
    template='plotly_white',
    margin=dict(l=40, r=40, t=50, b=40),
    font=dict(size=12),
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    legend_title_text='',
)


def apply_defaults(fig):
    fig.update_layout(**_LAYOUT_DEFAULTS)
    return fig


# Keep private alias for internal use
_apply_defaults = apply_defaults


def status_donut(df, title="Repair Status Distribution"):
    counts = df['repair_status'].value_counts().reset_index()
    counts.columns = ['status', 'count']
    color_map = STATUS_COLORS
    fig = px.pie(
        counts, values='count', names='status',
        color='status', color_discrete_map=color_map,
        hole=0.45, title=title,
    )
    fig.update_traces(textinfo='percent', textposition='inside')
    return _apply_defaults(fig)


def horizontal_bar(data, x, y, title, color=None, color_discrete_map=None, text=None):
    fig = px.bar(
        data, x=x, y=y, orientation='h', title=title,
        color=color, color_discrete_map=color_discrete_map, text=text,
    )
    fig.update_layout(yaxis=dict(autorange='reversed'))
    if text:
        fig.update_traces(textposition='outside')
    return _apply_defaults(fig)


def stacked_bar(data, x, y, color, title, orientation='v', barmode='stack', text=None):
    fig = px.bar(
        data, x=x, y=y, color=color, title=title,
        barmode=barmode, orientation=orientation,
        color_discrete_map=STATUS_COLORS, text=text,
    )
    return _apply_defaults(fig)


def line_chart(data, x, y, title, color=None, markers=True, text=None):
    fig = px.line(
        data, x=x, y=y, title=title, color=color, markers=markers, text=text,
    )
    if text:
        fig.update_traces(textposition='top center')
    return _apply_defaults(fig)


def area_chart(data, x, y, color, title):
    fig = px.area(
        data, x=x, y=y, color=color, title=title,
        color_discrete_map=STATUS_COLORS,
    )
    return _apply_defaults(fig)


def scatter_chart(data, x, y, size, color, title, hover_name=None, text=None):
    fig = px.scatter(
        data, x=x, y=y, size=size, color=color, title=title,
        hover_name=hover_name, text=text,
    )
    if text:
        fig.update_traces(textposition='top center')
    return _apply_defaults(fig)


def heatmap(data, title, color_label="Count"):
    fig = go.Figure(data=go.Heatmap(
        z=data.values,
        x=data.columns.tolist(),
        y=data.index.tolist(),
        colorscale='YlOrRd',
        colorbar=dict(title=color_label),
        hoverongaps=False,
        text=data.values,
        texttemplate='%{text}',
    ))
    fig.update_layout(title=title)
    return _apply_defaults(fig)
