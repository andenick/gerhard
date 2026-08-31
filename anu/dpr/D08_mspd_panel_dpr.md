# D08: Treasury MSPD Panel — Data Provenance Record

## What this covers
S026: the Treasury securities panel built from the Monthly Statement of the
Public Debt (MSPD) tables: outstanding by security class, marketable vs
non-marketable detail, and STRIPS.

## Source
- **Name**: US Treasury Fiscal Data API (MSPD endpoints)
- **URL**: https://fiscaldata.treasury.gov/api-documentation/
- **License**: public domain (U.S. federal government work)
- **Retrieved**: live-refresh lane; panel vintage 2026-05-12
- **Format**: JSON API, paginated

## Construction method
1. **Fetch**: `anu/scripts/L02_fetch_treasury_mspd.py` (or the pipeline's
   L105) pulls the five MSPD tables from 2001-01 onward.
2. **Build**: P115 standardizes security-class labels across table vintages
   and writes `Output/Data/treasury_security_panel.xlsx`.

## Transformations applied
- Five-table fetch with `record_date >= 2001-01-01` filter
- Security-type label harmonization across vintages
- Monthly aggregation

## Known issues
- Security-class labels change across Treasury reporting vintages; P115
  maps to a stable taxonomy but pre-2015 classes are coarser.

## Validation
V01 checks presence, coverage (2001-01..2026-02), non-null record dates.
