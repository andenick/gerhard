# D03: IMF World Economic Outlook Panel — Data Provenance Record

## What this covers
S021: the IMF WEO panel (macro-fiscal aggregates and projections for 190+
economies), integrated with the panel spine.

## Source
- **Name**: IMF World Economic Outlook database
- **URL**: https://www.imf.org/en/Publications/WEO/weo-database
- **License**: IMF terms of use — free with attribution
- **Retrieved**: 2026-05-12 (registry vintage)
- **Format**: WEO database download (Excel/CSV), placed under `$DATA_ROOT/IMF/`

## Construction method
1. **L95** extracts the WEO indicator block (GDP growth, fiscal balances,
   debt ratios, projections) from the WEO database file.
2. **P105** integrates into a country-year panel, including projection years.

## Transformations applied
- WEO subject-descriptor reshaping to tidy columns
- Country-code normalization
- Projection years retained to 2030 (flagged in the registry)

## Known issues
- WEO vintages change twice a year; the panel reflects the April 2025-or-later
  vintage documented in `data/MANIFEST.md`.
- Projection years (post-current) are estimates published by the IMF, not
  observations.

## Validation
V01 checks presence, coverage (1980-2030), and non-null keys.
