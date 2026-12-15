"""All Dash callbacks live here so layout and logic stay separate."""
from __future__ import annotations

from dash import Dash, Input, Output, html

from . import charts
from .data import transforms as T
from .data.insights import build_insights
from .data.loader import load_kev


def _fmt_days(v) -> str:
    return "–" if v is None else f"{v:.0f}"


def register(app: Dash) -> None:
    @app.callback(
        Output("kpi-total", "children"),
        Output("kpi-12m", "children"),
        Output("kpi-ransom", "children"),
        Output("kpi-window", "children"),
        Output("kpi-vendor", "children"),
        Output("g-trend", "figure"),
        Output("insights", "children"),
        Output("g-vendors", "figure"),
        Output("g-cwe", "figure"),
        Output("g-tree", "figure"),
        Output("g-ransom", "figure"),
        Output("g-calendar", "figure"),
        Output("g-remed", "figure"),
        Input("year-range", "value"),
        Input("vendor-filter", "value"),
        Input("ransomware-only", "value"),
    )
    def update(year_range, vendors, ransom_only):
        df = T.apply_filters(
            load_kev(), tuple(year_range), vendors or None, bool(ransom_only)
        )
        k = T.kpis(df)
        return (
            f"{k['total']:,}",
            f"{k['last_12m']:,}",
            f"{k['ransomware_share']:.0f}%",
            _fmt_days(k["median_window"]),
            k["top_vendor"],
            charts.monthly_trend(df),
            [html.Li(s) for s in build_insights(df)],
            charts.vendor_bars(df),
            charts.cwe_bars(df),
            charts.product_treemap(df),
            charts.ransomware_share(df),
            charts.calendar_heatmap(df),
            charts.remediation_window(df),
        )
