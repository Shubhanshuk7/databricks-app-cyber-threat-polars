"""Ransomware linkage over time."""
from __future__ import annotations

import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

from ..config import BASE, INK, SIGNAL
from ..data import transforms as T
from .theme import empty, style


def ransomware_share(df: pl.DataFrame) -> go.Figure:
    y = T.yearly_summary(df)
    if y.is_empty():
        return empty()
    years = y["year"].to_list()
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_bar(x=years, y=y["total"].to_list(), name="Added that year", marker_color=BASE,
                opacity=0.35, hovertemplate="%{x}: %{y} added<extra></extra>")
    fig.add_bar(x=years, y=y["ransomware"].to_list(), name="Tied to ransomware",
                marker_color=SIGNAL, hovertemplate="%{x}: %{y} ransomware-linked<extra></extra>")
    fig.add_scatter(x=years, y=y["share"].to_list(), name="Share tied to ransomware (%)",
                    mode="lines+markers", line=dict(color=INK, width=2.5),
                    hovertemplate="%{x}: %{y:.1f}%<extra></extra>", secondary_y=True)
    fig.update_layout(barmode="overlay", hovermode="x unified")
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(title_text="Vulnerabilities", secondary_y=False)
    fig.update_yaxes(title_text="Share (%)", rangemode="tozero", showgrid=False, secondary_y=True)
    return style(fig, 360)
