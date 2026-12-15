"""Small reusable UI pieces."""
from __future__ import annotations

from dash import dcc, html


def kpi(id_: str, label: str) -> html.Div:
    return html.Div(
        [html.Div(id=id_, className="kpi-value"), html.Div(label, className="kpi-label")],
        className="kpi",
    )


def card(title: str, subtitle: str, graph_id: str, className: str = "") -> html.Section:
    return html.Section(
        [
            html.H3(title, className="card-title"),
            html.P(subtitle, className="card-sub"),
            dcc.Graph(id=graph_id, config={"displayModeBar": False}),
        ],
        className=f"card {className}".strip(),
    )
