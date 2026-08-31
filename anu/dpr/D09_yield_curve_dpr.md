# D09: Daily Yield Curve Panel — Data Provenance Record

## What this covers
S027: daily US Treasury yield curve rates — nominal CM par yields across
eleven maturities, TIPS real yields, spreads, breakeven inflation, and the
fed funds rate.

## Source
- **Name**: FRED, Federal Reserve Bank of St. Louis (Treasury constant
  maturity and TIPS series)
- **URL**: https://fred.stlouisfed.org/
- **License**: FRED terms of use — free with attribution
  (https://fred.stlouisfed.org/fred-terms-of-use)
- **Retrieved**: live-refresh lane; panel vintage 2026-05-12
- **Format**: FRED API (JSON observations); **requires a free
  `FRED_API_KEY`**

## Construction method
1. **Fetch**: `anu/scripts/L05_fetch_yield_curves.py` (or the pipeline's
   L110) pulls the 19 FRED series listed in the script.
2. **Build**: P120 merges on date and writes
   `Output/Data/yield_curve_daily.xlsx`.

## Transformations applied
- FRED observation parse; '.' sentinels to NaN
- Outer merge on date (daily)

## Known issues
- Early coverage is sparse per maturity (1-month CM begins 2001; the panel
  starts 1954 via the longest series).

## Validation
V01 checks presence, coverage (1954-07..2026-04), percent-family bounds,
non-null dates.
