"""Download the CISA KEV catalog CSV into data/ and sanity-check it.

Run locally (or in CI) whenever you want fresh data:

    python scripts/fetch_kev.py
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cyberdash.config import DATA_PATH, KEV_CSV_URL  # noqa: E402

EXPECTED = {"cveID", "vendorProject", "product", "dateAdded"}


def main() -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(KEV_CSV_URL, headers={"User-Agent": "cyber-threat-dash/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - fixed https URL
        payload = resp.read()

    tmp = DATA_PATH.with_suffix(".tmp")
    tmp.write_bytes(payload)
    df = pl.read_csv(tmp, infer_schema_length=0, encoding="utf8-lossy")
    missing = EXPECTED - set(df.columns)
    if missing or df.is_empty():
        tmp.unlink(missing_ok=True)
        sys.exit(f"Unexpected file from CISA (missing columns: {sorted(missing)}). Nothing saved.")
    tmp.replace(DATA_PATH)
    print(f"Saved {df.height:,} rows to {DATA_PATH}")
    print(f"Newest entry: {df['dateAdded'].max()}")


if __name__ == "__main__":
    main()
