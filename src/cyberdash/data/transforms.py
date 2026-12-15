"""Pure Polars transformations: filters and chart-ready aggregates."""
from __future__ import annotations

import polars as pl

from ..config import CWE_NAMES


def apply_filters(
    df: pl.DataFrame,
    year_range: tuple[int, int] | None = None,
    vendors: list[str] | None = None,
    ransomware_only: bool = False,
) -> pl.DataFrame:
    if year_range:
        df = df.filter(pl.col("year").is_between(year_range[0], year_range[1]))
    if vendors:
        df = df.filter(pl.col("vendorProject").is_in(vendors))
    if ransomware_only:
        df = df.filter(pl.col("ransomware"))
    return df


def kpis(df: pl.DataFrame) -> dict:
    if df.is_empty():
        return {"total": 0, "last_12m": 0, "ransomware_share": 0.0,
                "top_vendor": "–", "median_window": None, "latest": None}
    latest = df["dateAdded"].max()
    cutoff = latest.replace(year=latest.year - 1)
    top = df.group_by("vendorProject").len().sort(["len", "vendorProject"], descending=[True, False])
    return {
        "total": df.height,
        "last_12m": df.filter(pl.col("dateAdded") > cutoff).height,
        "ransomware_share": float(df["ransomware"].mean()) * 100,
        "top_vendor": top["vendorProject"][0],
        "median_window": df["remediation_days"].median(),
        "latest": latest,
    }


def monthly_additions(df: pl.DataFrame, window: int = 12) -> pl.DataFrame:
    """Entries added per month, gap-filled, with a rolling average."""
    if df.is_empty():
        return pl.DataFrame(schema={"month_start": pl.Date, "added": pl.UInt32,
                                    "ransomware": pl.UInt32, "rolling": pl.Float64})
    months = pl.date_range(
        df["month_start"].min(), df["month_start"].max(), interval="1mo", eager=True
    ).alias("month_start")
    counts = df.group_by("month_start").agg(
        added=pl.len(), ransomware=pl.col("ransomware").sum()
    )
    return (
        months.to_frame()
        .join(counts, on="month_start", how="left")
        .with_columns(pl.col("added", "ransomware").fill_null(0))
        .with_columns(rolling=pl.col("added").rolling_mean(window_size=window, min_samples=3))
        .sort("month_start")
    )


def yearly_summary(df: pl.DataFrame) -> pl.DataFrame:
    return (
        df.group_by("year")
        .agg(total=pl.len(), ransomware=pl.col("ransomware").sum())
        .with_columns(share=pl.col("ransomware") / pl.col("total") * 100)
        .sort("year")
    )


def top_vendors(df: pl.DataFrame, n: int = 12) -> pl.DataFrame:
    return (
        df.group_by("vendorProject")
        .agg(total=pl.len(), ransomware=pl.col("ransomware").sum())
        .with_columns(other=pl.col("total") - pl.col("ransomware"))
        .sort(["total", "vendorProject"], descending=[True, False])
        .head(n)
    )


def top_cwes(df: pl.DataFrame, n: int = 12) -> pl.DataFrame:
    out = (
        df.select("cwe_list", "ransomware")
        .explode("cwe_list")
        .drop_nulls("cwe_list")
        .rename({"cwe_list": "cwe"})
        .group_by("cwe")
        .agg(total=pl.len(), ransomware=pl.col("ransomware").sum())
        .sort(["total", "cwe"], descending=[True, False])
        .head(n)
    )
    names = pl.col("cwe").replace_strict(CWE_NAMES, default=None)
    return out.with_columns(
        label=pl.when(names.is_not_null())
        .then(pl.col("cwe") + " · " + names)
        .otherwise(pl.col("cwe"))
    )


def calendar_matrix(df: pl.DataFrame) -> tuple[list[int], list[list[int]]]:
    """Years x 12 months matrix of additions for the heatmap."""
    if df.is_empty():
        return [], []
    counts = df.group_by("year", "month").len()
    lookup = {(r["year"], r["month"]): r["len"] for r in counts.iter_rows(named=True)}
    years = sorted(df["year"].unique().to_list())
    return years, [[lookup.get((y, m), 0) for m in range(1, 13)] for y in years]


def vendor_product_tree(df: pl.DataFrame, n_vendors: int = 15, n_products: int = 6) -> pl.DataFrame:
    keep = top_vendors(df, n_vendors)["vendorProject"]
    return (
        df.filter(pl.col("vendorProject").is_in(keep))
        .group_by("vendorProject", "product")
        .agg(total=pl.len(), ransomware=pl.col("ransomware").sum())
        .sort(["vendorProject", "total"], descending=[False, True])
        .with_columns(rank=pl.col("total").rank("ordinal", descending=True).over("vendorProject"))
        .filter(pl.col("rank") <= n_products)
    )


def remediation_by_year(df: pl.DataFrame) -> pl.DataFrame:
    """Days CISA gave agencies to fix each entry (due date minus date added)."""
    return df.filter(
        pl.col("remediation_days").is_not_null() & (pl.col("remediation_days") >= 0)
    ).select("year", "remediation_days")


def vendor_options(df: pl.DataFrame, n: int = 60) -> list[str]:
    return top_vendors(df, n)["vendorProject"].to_list()
