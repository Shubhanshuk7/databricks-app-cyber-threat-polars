"""Who is being exploited: vendor ranking and vendor -> product treemap."""
from __future__ import annotations

import plotly.graph_objects as go
import polars as pl

from ..config import AMBER, BASE, INK, SIGNAL
from ..data import transforms as T
from .theme import empty, style


def vendor_bars(df: pl.DataFrame, n: int = 12) -> go.Figure:
    v = T.top_vendors(df, n).sort("total")  # ascending so the biggest sits on top
    if v.is_empty():
        return empty()
    y = v["vendorProject"].to_list()
    fig = go.Figure()
    fig.add_bar(y=y, x=v["other"].to_list(), name="Added", orientation="h", marker_color=BASE,
                hovertemplate="%{y}: %{x}<extra></extra>")
    fig.add_bar(y=y, x=v["ransomware"].to_list(), name="Tied to ransomware", orientation="h",
                marker_color=SIGNAL, hovertemplate="%{y}: %{x} ransomware-linked<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title="Vulnerabilities in the catalog")
    return style(fig, 420)


def product_treemap(df: pl.DataFrame) -> go.Figure:
    t = T.vendor_product_tree(df)
    if t.is_empty():
        return empty(height=420)
    vendors = t.group_by("vendorProject").agg(total=pl.col("total").sum()).sort("total", descending=True)
    ids, labels, parents, values, colors = [], [], [], [], []
    for v in vendors.iter_rows(named=True):
        ids.append(v["vendorProject"]); labels.append(v["vendorProject"])
        parents.append(""); values.append(0); colors.append(INK)
    for r in t.iter_rows(named=True):
        ids.append(f'{r["vendorProject"]}/{r["product"]}')
        labels.append(r["product"]); parents.append(r["vendorProject"])
        values.append(r["total"])
        colors.append(SIGNAL if r["ransomware"] > 0 else AMBER)
    fig = go.Figure(go.Treemap(
        ids=ids, labels=labels, parents=parents, values=values, branchvalues="remainder",
        marker=dict(colors=colors, line=dict(width=1, color="white")),
        textfont=dict(color="white"),
        hovertemplate="%{label}: %{value}<extra></extra>",
    ))
    return style(fig, 420, margin=dict(l=0, r=0, t=0, b=0))
