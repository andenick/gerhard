# D10: Treasury Auction Panel — Data Provenance Record

## What this covers
S028: US Treasury auction results — offering amounts, bid-to-cover ratios,
yields, by security type and auction month.

## Source
- **Name**: US Treasury Fiscal Data API (auctions query)
- **URL**: https://fiscaldata.treasury.gov/api-documentation/
- **License**: public domain (U.S. federal government work)
- **Retrieved**: live-refresh lane; panel vintage 2026-05-12
- **Format**: JSON API, paginated (v2 endpoint with v1 fallback)

## Construction method
1. **Fetch**: `anu/scripts/L07_fetch_treasury_auctions.py` (or the
   pipeline's L115) pulls auction records.
2. **Build**: P125 aggregates to auction-month x security-type and writes
   `Output/Data/treasury_auction_panel.xlsx`.

## Transformations applied
- Paginated API fetch with endpoint fallback
- Auction-date to auction-month bucketing
- Bid-to-cover and yield numeric casting

## Known issues
- Coverage begins 1979-10 in the API; some early security types lack
  bid-cover fields.

## Validation
V01 checks presence, coverage (1979-10..2026-04), non-null auction months.
