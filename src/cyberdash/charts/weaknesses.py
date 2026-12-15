"""What kind of flaws get exploited (CWE classes)."""
from __future__ import annotations

import plotly.graph_objects as go
import polars as pl

from ..config import BASE, SIGNAL
from ..data import transforms as T
from .theme import empty, style


def cwe_bars(df: pl.DataFrame, n: int = 12) -> go.Figure:
    c = T.top_cwes(df, n).sort("total")
    if c.is_empty():
        return empty("No weakness (CWE) data for the current filters.")
    y = c["label"].to_list()
    fig = go.Figure()
    fig.add_bar(y=y, x=(c["total"] - c["ransomware"]).to_list(), orientation="h",
                name="Added", marker_color=BASE, hovertemplate="%{y}: %{x}<extra></extra>")
    fig.add_bar(y=y, x=c["ransomware"].to_list(), orientation="h", name="Tied to ransomware",
                marker_color=SIGNAL, hovertemplate="%{y}: %{x} ransomware-linked<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title="Vulnerabilities in the catalog")
    return style(fig, 420)
