"""Load and enrich the CISA KEV catalog with Polars."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import polars as pl

from ..config import DATA_PATH

REQUIRED = ["cveID", "vendorProject", "product", "dateAdded"]
OPTIONAL = [
    "vulnerabilityName",
    "shortDescription",
    "requiredAction",
    "dueDate",
    "knownRansomwareCampaignUse",
    "notes",
    "cwes",
]


class DataNotFoundError(FileNotFoundError):
    """Raised when the KEV CSV has not been downloaded yet."""


def read_raw(path: Path) -> pl.DataFrame:
    """Read the source file. Everything is read as text, then cast explicitly."""
    if not path.exists():
        raise DataNotFoundError(
            f"{path} not found. Run `python scripts/fetch_kev.py` to download it."
        )
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pl.read_excel(path)  # requires fastexcel
    return pl.read_csv(path, infer_schema_length=0, encoding="utf8-lossy")


def enrich(raw: pl.DataFrame) -> pl.DataFrame:
    """Type the columns and add derived fields used by the charts."""
    missing = [c for c in REQUIRED if c not in raw.columns]
    if missing:
        raise ValueError(f"KEV file is missing required columns: {missing}")
    for col in OPTIONAL:
        if col not in raw.columns:
            raw = raw.with_columns(pl.lit(None, dtype=pl.String).alias(col))

    df = raw.select(REQUIRED + OPTIONAL).with_columns(
        pl.col("dateAdded").cast(pl.String).str.to_date("%Y-%m-%d", strict=False),
        pl.col("dueDate").cast(pl.String).str.to_date("%Y-%m-%d", strict=False),
        pl.col("vendorProject").str.strip_chars(),
        pl.col("product").str.strip_chars(),
    )
    return (
        df.drop_nulls("dateAdded")
        .with_columns(
            year=pl.col("dateAdded").dt.year(),
            month=pl.col("dateAdded").dt.month(),
            month_start=pl.col("dateAdded").dt.truncate("1mo"),
            ransomware=(pl.col("knownRansomwareCampaignUse") == "Known"),
            remediation_days=(pl.col("dueDate") - pl.col("dateAdded")).dt.total_days(),
        )
        .with_columns(
            cwe_list=pl.col("cwes")
            .fill_null("")
            .str.replace_all(r"[\s|;]+", ",")
            .str.split(",")
            .list.eval(pl.element().filter(pl.element().str.starts_with("CWE-")))
        )
        .sort("dateAdded")
    )


@lru_cache(maxsize=4)
def _load_cached(path_str: str, mtime: float) -> pl.DataFrame:  # noqa: ARG001
    return enrich(read_raw(Path(path_str)))


def load_kev(path: Path | None = None) -> pl.DataFrame:
    """Load the catalog; re-reads automatically if the file changes on disk."""
    path = path or DATA_PATH
    mtime = path.stat().st_mtime if path.exists() else 0.0
    return _load_cached(str(path), mtime)
