"""Plain-language takeaways computed from the filtered data."""
from __future__ import annotations

import polars as pl

from . import transforms as T


def build_insights(df: pl.DataFrame) -> list[str]:
    if df.is_empty():
        return ["No entries match the current filters."]
    out: list[str] = []

    y = T.yearly_summary(df)
    peak = y.sort(["total", "year"], descending=[True, True]).row(0, named=True)
    out.append(f"{peak['year']} was the busiest year, with {peak['total']} vulnerabilities confirmed as exploited.")

    v = T.top_vendors(df, 1).row(0, named=True)
    share = v["total"] / df.height * 100
    out.append(f"{v['vendorProject']} accounts for {share:.0f}% of entries, more than any other vendor.")

    if y.height >= 2:
        first, last = y.row(0, named=True), y.row(y.height - 1, named=True)
        out.append(
            f"The share tied to ransomware went from {first['share']:.0f}% in {first['year']} "
            f"to {last['share']:.0f}% in {last['year']}. Ransomware links are added after the fact, "
            "so recent years are likely understated."
        )

    c = T.top_cwes(df, 1)
    if not c.is_empty():
        row = c.row(0, named=True)
        out.append(f"The most common weakness is {row['label']}, behind {row['total']} entries.")

    r = T.remediation_by_year(df).group_by("year").agg(med=pl.col("remediation_days").median()).sort("year")
    if r.height >= 2:
        a, b = r.row(0, named=True), r.row(r.height - 1, named=True)
        out.append(
            f"The typical patch deadline moved from {a['med']:.0f} days in {a['year']} "
            f"to {b['med']:.0f} days in {b['year']}."
        )
    return out
