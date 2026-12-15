"""Calendar heatmap: when additions cluster."""
from __future__ import annotations

import plotly.graph_objects as go
import polars as pl

from ..data import transforms as T
from .theme import empty, style

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SCALE = [[0, "#EEF2F6"], [0.25, "#BBD3E4"], [0.55, "#2A6F97"], [0.8, "#F2A541"], [1, "#E4572E"]]


def calendar_heatmap(df: pl.DataFrame) -> go.Figure:
    years, z = T.calendar_matrix(df)
    if not years:
        return empty()
    fig = go.Figure(go.Heatmap(
        z=z, x=MONTHS, y=[str(y) for y in years], colorscale=SCALE, xgap=3, ygap=3,
        colorbar=dict(title="Added", thickness=10, len=0.8),
        hovertemplate="%{y} %{x}: %{z} added<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", type="category")
    return style(fig, 360)
