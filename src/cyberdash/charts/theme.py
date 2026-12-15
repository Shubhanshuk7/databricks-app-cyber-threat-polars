"""Shared Plotly styling and empty-state handling."""
from __future__ import annotations

import plotly.graph_objects as go

from ..config import FONT_BODY, GRID, INK, MUTED, PANEL


def style(fig: go.Figure, height: int = 360, **layout) -> go.Figure:
    layout.setdefault("margin", dict(l=8, r=8, t=8, b=8))
    fig.update_layout(
        height=height,
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(family=FONT_BODY, color=INK, size=12),
        hoverlabel=dict(font_family=FONT_BODY, bgcolor=INK, font_color="white", bordercolor=INK),
        legend=dict(orientation="h", y=1.1, x=0, font=dict(color=MUTED), bgcolor="rgba(0,0,0,0)"),
        **layout,
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickfont=dict(color=MUTED))
    return fig


def empty(message: str = "No entries match the current filters.", height: int = 360) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font=dict(color=MUTED, size=14))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return style(fig, height)
