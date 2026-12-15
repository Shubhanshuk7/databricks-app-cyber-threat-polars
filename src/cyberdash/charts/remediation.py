"""How much time defenders are given to patch."""
from __future__ import annotations

import plotly.graph_objects as go
import polars as pl

from ..config import BASE
from ..data import transforms as T
from .theme import empty, style


def remediation_window(df: pl.DataFrame) -> go.Figure:
    r = T.remediation_by_year(df)
    if r.is_empty():
        return empty("No due-date data for the current filters.")
    fig = go.Figure()
    for year in sorted(r["year"].unique().to_list()):
        vals = r.filter(pl.col("year") == year)["remediation_days"].to_list()
        fig.add_box(y=vals, name=str(year), marker_color=BASE, line=dict(color=BASE),
                    boxpoints=False, showlegend=False,
                    hovertemplate="%{y} days<extra>" + str(year) + "</extra>")
    fig.update_yaxes(title="Days from listing to due date", type="log")
    fig.update_xaxes(type="category")
    return style(fig, 360)
