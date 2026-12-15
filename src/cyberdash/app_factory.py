"""Create the Dash app."""
from __future__ import annotations

from pathlib import Path

import polars as pl
from dash import Dash, html

from . import callbacks
from .config import FONTS_URL
from .data.loader import DataNotFoundError, load_kev
from .layout.page import build_layout


def _setup_message(err: Exception) -> html.Div:
    return html.Div(
        [
            html.H1("The data file is missing"),
            html.P(str(err)),
            html.Pre("python scripts/fetch_kev.py"),
        ],
        className="page setup",
    )


def create_app() -> Dash:
    app = Dash(
        __name__,
        external_stylesheets=[FONTS_URL],
        title="Cyber threat trends",
        suppress_callback_exceptions=True,
        assets_folder=str(Path(__file__).resolve().parents[2] / "assets"),
    )
    try:
        df: pl.DataFrame = load_kev()
    except DataNotFoundError as err:
        app.layout = _setup_message(err)
        return app
    app.layout = build_layout(df)
    callbacks.register(app)
    return app
