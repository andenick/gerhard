# D05: Treasury Average Interest Rates Panel — Data Provenance Record

## What this covers
S023: average interest rates on US Treasury marketable debt, by security type
and maturity band.

## Source
- **Name**: US Treasury Fiscal Data API (average interest rates)
- **URL**: https://fiscaldata.treasury.gov/api-documentation/
- **License**: public domain (U.S. federal government work)
- **Retrieved**: live-refresh lane; panel vintage 2026-05-12
- **Format**: JSON API, paginated

## Construction method
1. **Fetch**: `anu/scripts/L04_fetch_avg_interest_rates.py` (or the pipeline's
   L108) pulls all records from the avg-interest-rates endpoint.
2. **Build**: P108 pivots to a month x security-type panel and writes
   `Output/Data/treasury_interest_rates_panel.xlsx`.

## Transformations applied
- Paginated API fetch
- Security-type/maturity-band reshaping
- Rate columns cast to numeric percent

## Known issues
- Coverage begins 2001 (the API's own start).

## Validation
V01 checks presence, coverage (2001-2026), percent-family bounds, non-null
dates.
