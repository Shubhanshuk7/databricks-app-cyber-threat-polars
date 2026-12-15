"""Page layout (no callbacks here)."""
from __future__ import annotations

import polars as pl
from dash import dcc, html

from ..config import SOURCE_PAGE
from ..data import transforms as T
from .components import card, kpi


def build_layout(df: pl.DataFrame) -> html.Div:
    y_min, y_max = int(df["year"].min()), int(df["year"].max())
    latest = df["dateAdded"].max()
    return html.Div(
        [
            html.Header(
                [
                    html.H1("What attackers are exploiting"),
                    html.P(
                        "Every vulnerability CISA has confirmed is being used in real attacks, "
                        "from late 2021 to today. Use the filters to focus on a period or vendor.",
                        className="lede",
                    ),
                ],
                className="hero",
            ),
            html.Div(
                [
                    kpi("kpi-total", "vulnerabilities confirmed as exploited"),
                    kpi("kpi-12m", "added in the last 12 months"),
                    kpi("kpi-ransom", "linked to ransomware campaigns"),
                    kpi("kpi-window", "median days given to patch"),
                    kpi("kpi-vendor", "most affected vendor"),
                ],
                className="kpis",
            ),
            html.Section(
                [
                    html.Div(
                        [
                            html.Label("Years added", htmlFor="year-range"),
                            dcc.RangeSlider(
                                id="year-range", min=y_min, max=y_max, step=1, value=[y_min, y_max],
                                marks={y: str(y) for y in range(y_min, y_max + 1)},
                                allowCross=False,
                            ),
                        ],
                        className="filter wide",
                    ),
                    html.Div(
                        [
                            html.Label("Vendors", htmlFor="vendor-filter"),
                            dcc.Dropdown(
                                id="vendor-filter", options=T.vendor_options(df), multi=True,
                                placeholder="All vendors",
                            ),
                        ],
                        className="filter",
                    ),
                    html.Div(
                        [
                            dcc.Checklist(
                                id="ransomware-only",
                                options=[{"label": " Only ransomware-linked", "value": "yes"}],
                                value=[],
                            )
                        ],
                        className="filter toggle",
                    ),
                ],
                className="filters",
            ),
            card("New exploited vulnerabilities per month",
                 "Red is the part later tied to ransomware. The line smooths the trend over 12 months.",
                 "g-trend", "span-12 hero-chart"),
            html.Section(
                [html.H3("What stands out", className="card-title"),
                 html.Ul(id="insights", className="insights")],
                className="card span-12 insight-card",
            ),
            card("Vendors with the most entries", "Top 12 in the selected period.",
                 "g-vendors", "span-6"),
            card("Weakness types behind the exploits", "The flaw category (CWE) assigned to each entry.",
                 "g-cwe", "span-6"),
            card("Vendor and product map", "Rectangle size is entry count. Red marks a product with a ransomware link.",
                 "g-tree", "span-12"),
            card("Ransomware linkage by year", "Bars are counts; the line is the share of that year's entries.",
                 "g-ransom", "span-6"),
            card("When entries get added", "Darker cells are busier months.", "g-calendar", "span-6"),
            card("How long defenders get to patch", "Days from listing to due date, per year (log scale).",
                 "g-remed", "span-12"),
            html.Footer(
                [
                    html.Span("Source: "),
                    html.A("CISA Known Exploited Vulnerabilities catalog", href=SOURCE_PAGE,
                           target="_blank", rel="noopener"),
                    html.Span(f". Data through {latest:%d %b %Y}. "),
                    html.Span(
                        "The catalog lists vulnerabilities with confirmed exploitation. It is a strong "
                        "signal of attacker focus, but it does not count every attack or every incident."
                    ),
                ],
                className="footer",
            ),
        ],
        className="page",
    )
