from datetime import date

import polars as pl

from cyberdash.data import transforms as T
from cyberdash.data.insights import build_insights
from cyberdash.data.loader import enrich


def _raw() -> pl.DataFrame:
    return pl.DataFrame(
        {
            "cveID": ["CVE-1", "CVE-2", "CVE-3", "CVE-4"],
            "vendorProject": ["Microsoft", "Microsoft", "Cisco", "Apache"],
            "product": ["Windows", "Exchange", "IOS", "Log4j"],
            "dateAdded": ["2022-01-10", "2022-02-15", "2023-03-01", "2023-03-20"],
            "dueDate": ["2022-01-24", "2022-03-01", "2023-03-22", "2023-04-10"],
            "knownRansomwareCampaignUse": ["Known", "Unknown", "Unknown", "Known"],
            "cwes": ["CWE-79, CWE-89", "CWE-79", "", "CWE-502"],
        }
    )


def test_enrich_types_and_derived_columns():
    df = enrich(_raw())
    assert df.schema["dateAdded"] == pl.Date
    assert df["ransomware"].to_list() == [True, False, False, True]
    assert df["remediation_days"].to_list() == [14, 14, 21, 21]
    assert df["cwe_list"].to_list()[0] == ["CWE-79", "CWE-89"]
    assert df["cwe_list"].to_list()[2] == []


def test_filters_and_kpis():
    df = enrich(_raw())
    f = T.apply_filters(df, (2023, 2023), ["Cisco", "Apache"], ransomware_only=True)
    assert f["cveID"].to_list() == ["CVE-4"]
    k = T.kpis(df)
    assert k["total"] == 4 and k["top_vendor"] == "Microsoft"
    assert k["ransomware_share"] == 50.0


def test_monthly_additions_fills_gaps():
    m = T.monthly_additions(enrich(_raw()))
    assert m.height == 15  # Jan 2022 .. Mar 2023
    assert m["added"].sum() == 4


def test_top_cwes_and_heatmap():
    df = enrich(_raw())
    c = T.top_cwes(df, 5)
    assert c.row(0, named=True)["cwe"] == "CWE-79"
    years, z = T.calendar_matrix(df)
    assert years == [2022, 2023] and sum(map(sum, z)) == 4


def test_insights_and_empty_inputs():
    df = enrich(_raw())
    assert len(build_insights(df)) >= 4
    empty = df.clear()
    assert build_insights(empty) == ["No entries match the current filters."]
    assert T.kpis(empty)["total"] == 0
