# D07: FRED US Monetary Panel — Data Provenance Record

## What this covers
S025: US monetary aggregates and policy rates (M1, M2, monetary base, Fed
balance sheet, fed funds, SOFR, prime rate, reserves) merged into one panel.

## Source
- **Name**: FRED, Federal Reserve Bank of St. Louis
- **URL**: https://fred.stlouisfed.org/
- **License**: FRED terms of use — free with attribution
  (https://fred.stlouisfed.org/fred-terms-of-use)
- **Retrieved**: live-refresh lane; panel vintage 2026-05-12
- **Format**: FRED API (JSON observations); **requires a free
  `FRED_API_KEY`**

## Construction method
1. **Fetch**: `anu/scripts/L06_fetch_fred_monetary.py` (or the pipeline's
   L111) pulls each series from the FRED observations endpoint.
2. **Build**: P111 merges the series on date and writes
   `Output/Data/us_monetary_panel.xlsx`.

## Transformations applied
- FRED observation parse (date, numeric value; '.' sentinels to NaN)
- Outer merge on date (mixed frequencies retained: daily/weekly/monthly
  series are joined on their observation dates)

## Known issues
- Mixed-frequency join: daily and monthly series share one date index; users
  filtering at monthly granularity should forward-fill consciously.
- Units differ per column (billions USD for stocks, percent for rates).

## Validation
V01 checks presence, coverage (1954-07..2026-03), percent-family bounds on
rate columns, non-null dates.
