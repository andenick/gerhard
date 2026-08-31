# D04: US Treasury Monthly Treasury Statement Panel — Data Provenance Record

## What this covers
S022: US federal receipts and outlays by category, from the Monthly Treasury
Statement (MTS).

## Source
- **Name**: US Treasury Fiscal Data API (MTS, table 4)
- **URL**: https://fiscaldata.treasury.gov/api-documentation/
- **License**: public domain (U.S. federal government work)
- **Retrieved**: live-refresh lane; panel vintage 2026-05-12
- **Format**: JSON API, paginated

## Construction method
1. **Fetch**: `anu/scripts/L01_fetch_treasury_mts.py` (or the pipeline's L106)
   pulls all pages of MTS table 4 (receipts and outlays by category).
2. **Build**: P106 cleans category labels, pivots to a month x category panel,
   and writes `Output/Data/us_mts_panel.xlsx`.

## Transformations applied
- Paginated API fetch (10,000 records/page)
- Category-code to label mapping
- Monthly aggregation to fiscal-period sums where the source reports
  year-to-date figures

## Known issues
- MTS reports mix monthly and fiscal-year-to-date figures by table; P106
  reconciles to calendar months (2026 vintage reaches 2015 onward).
- The API adds new months continuously; the site refreshes this series via
  its live-refresh lane.

## Validation
V01 checks presence, monthly coverage (2015-2026), USD non-negativity on
outstanding-debt-like columns via unit bounds where applicable, and non-null
dates.
