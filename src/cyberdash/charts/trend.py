"""Hero chart: how fast new actively-exploited vulnerabilities are being confirmed."""
from __future__ import annotations

import plotly.graph_objects as go
import polars as pl

from ..config import BASE, INK, SIGNAL
from ..data import transforms as T
from .theme import empty, style


def monthly_trend(df: pl.DataFrame) -> go.Figure:
    m = T.monthly_additions(df)
    if m.is_empty():
        return empty(height=400)
    x = m["month_start"].to_list()
    other = (m["added"] - m["ransomware"]).to_list()
    fig = go.Figure()
    fig.add_bar(x=x, y=other, name="Added", marker_color=BASE,
                hovertemplate="%{x|%b %Y}: %{y} added<extra></extra>")
    fig.add_bar(x=x, y=m["ransomware"].to_list(), name="Added and tied to ransomware",
                marker_color=SIGNAL,
                hovertemplate="%{x|%b %Y}: %{y} ransomware-linked<extra></extra>")
    fig.add_scatter(x=x, y=m["rolling"].to_list(), name="12-month average",
                    mode="lines", line=dict(color=INK, width=2.5),
                    hovertemplate="%{y:.1f} per month (12-mo avg)<extra></extra>")
    fig.update_layout(barmode="stack", hovermode="x unified", bargap=0.15)
    fig.update_yaxes(title="Vulnerabilities added per month")
    return style(fig, 400)
