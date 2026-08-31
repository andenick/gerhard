# D12: Treasury Market / MSPD Analysis Module — Data Provenance Record

## What this covers
The nine Treasury-market site datasets (TR01-TR09): the comprehensive
Treasury time series, security-level duration comparisons, QE duration
extraction timeline and program-impact summary, monthly/annual outstanding
summaries, the regulatory timeline, and the duration-outstanding analysis.

## Source
- **Name**: US Treasury Monthly Statement of the Public Debt (MSPD), via the
  Fiscal Data API
- **URL**: https://fiscaldata.treasury.gov/datasets/monthly-statement-public-debt/
- **License**: public domain (U.S. federal government work)
- **Retrieved**: 2026-08-04 (module vintage)
- **Format**: JSON API (fetched) -> CSV analyses (computed)

## Construction method
1. **Fetch**: the five MSPD tables from the Fiscal Data API (shipped:
   `Technical/src/pipeline/L_load/L105_fetch_mspd_tables.py` and
   `anu/scripts/L02_fetch_treasury_mspd.py`).
2. **Build panel**: P115 standardizes security classes
   (shipped: `Technical/src/pipeline/P_process/P115_build_mspd_panel.py`).
3. **Analyze**: the duration/QE/regulatory analyses are computed by the
   Treasury-market analysis module, which is **not yet shipped in this
   repository** (TODO: extract). Its outputs are the nine CSVs under
   `Analysis_Modules/MSPD/Output/Data/` that the site's cache builder reads.

## Transformations applied
- Maturity bucketing of MSPD security-level records
- Macaulay duration weighting by outstanding amount
- QE-program event windows and duration-extraction accounting
- Regulatory event timeline (manual, source-cited)

## Known issues
- **TODO: extract** — the analysis module that produces TR01-TR09 does not
  ship in this repo yet. A fresh clone can fetch the raw MSPD tables (L02)
  and build the S026 panel (P115), but cannot regenerate the duration/QE
  analyses. The module's extraction is tracked as follow-up work; until it
  lands, treat the nine datasets as documented inputs, not reproducible
  outputs.
- The comprehensive time series (TR01) currently ends 2020-12; the monthly
  summary (TR06) ends 2023-04 (module run dates).

## Validation
V01 reports these nine datasets as MISSING on a fresh clone until the module
ships; the registry marks them `quality.status = known_issues` for this
reason.
