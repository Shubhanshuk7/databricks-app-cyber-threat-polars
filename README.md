# Cyber Threat Trends: a Databricks App

An interactive Dash dashboard on which software vulnerabilities attackers are actually exploiting, built from
CISA's **Known Exploited Vulnerabilities (KEV) catalog**. Data handling uses **Polars** (no pandas), and the
source is a plain CSV.

## Data source

[CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog),
published by the US Cybersecurity and Infrastructure Security Agency. Each row is a CVE that CISA has confirmed
is being exploited in the wild.

**What this is and isn't:** KEV is a strong, authoritative signal of attacker focus. It does not count every
attack or incident, and the ransomware flag is added after the fact, so recent years tend to be understated.

## What's in the dashboard

| Visual | Question it answers |
|---|---|
| Monthly additions + 12-month average | Is the pace of newly exploited flaws speeding up? |
| "What stands out" | Auto-generated takeaways that update with your filters |
| Vendor bars and vendor/product treemap | Whose software is hit most? |
| Weakness types (CWE) | Which kinds of bugs get exploited? |
| Ransomware linkage by year | How much exploitation is tied to ransomware? |
| Calendar heatmap | When do additions cluster? |
| Patch-deadline boxplots | How much time are defenders given? |

Filters: year range, vendor, ransomware-only.

## Project layout

```
app.py                     entry point (local + Databricks Apps)
app.yaml                   Databricks Apps config
scripts/fetch_kev.py       downloads + validates the CSV into data/
src/cyberdash/
  config.py                paths, palette, CWE names
  data/loader.py           read CSV, type columns, derive fields (Polars)
  data/transforms.py       filters + chart-ready aggregates (pure functions)
  data/insights.py         plain-language takeaways
  charts/                  one module per chart, each returns a Plotly figure
  layout/                  page + reusable components
  callbacks.py             all Dash callbacks
  app_factory.py           builds the app
assets/style.css           styling
tests/                     pytest for loader/transforms
```

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python scripts/fetch_kev.py        # downloads data/known_exploited_vulnerabilities.csv
python app.py                      # http://localhost:8050
pytest
```

To refresh the data later, run `python scripts/fetch_kev.py` again; the app reloads the file when it changes.

## Deploy to Databricks Apps

1. Run `python scripts/fetch_kev.py` and commit `data/known_exploited_vulnerabilities.csv`
   (outbound internet from the app is not guaranteed, so the CSV ships with the repo).
2. Push to GitHub.
3. In your workspace: **Compute > Apps > Create app > Custom**, then point it at the repo
   (or sync the folder with `databricks sync` / `databricks apps deploy`).
4. `app.yaml` starts the app with `python app.py`, which listens on `DATABRICKS_APP_PORT`.

## Swapping the source to Excel

Set `CYBERDASH_DATA_PATH` to an `.xlsx` file with the same column names. The loader switches to
`pl.read_excel` automatically (needs `fastexcel`, already in `requirements.txt`).
