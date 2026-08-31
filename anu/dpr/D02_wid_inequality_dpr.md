# D02: WID.world Inequality Panel — Data Provenance Record

## What this covers
S020: the inequality panel built from the World Inequality Database
distributional bulk files (income shares by percentile across countries).

## Source
- **Name**: World Inequality Database (WID.world)
- **URL**: https://wid.world/
- **License**: see https://wid.world/copyright/ (attribution required)
- **Retrieved**: 2026-05-12 (registry vintage)
- **Format**: bulk CSV (4.1 GB), placed under `Technical/data/raw/wid/`

## Construction method
1. **L90** extracts the distributional variables (income shares by percentile)
   from the WID bulk files.
2. **P100** integrates them into a country-year panel keyed on ISO codes,
   aligned with the WDI panel spine.

## Transformations applied
- WID variable-code filtering (share series only)
- Percentile metadata parsing into column names
- Country-year alignment to the panel spine

## Known issues
- The 4.1 GB bulk download is manual (see `data/MANIFEST.md`); the pipeline
  reads it from `Technical/data/raw/wid/`.
- Coverage extends to 1807 for a small set of countries (historical series).

## Validation
V01 checks presence, coverage (1807-2024), share-column bounds (0-100 via the
percent family), and non-null keys.
