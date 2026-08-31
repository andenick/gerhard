# D01: World Bank WDI Fiscal Panels — Data Provenance Record

## What this covers
The nineteen country-year panels (S001-S019) built from the World Bank World
Development Indicators bulk CSV: tax revenue, expenditure, debt, and the
comparative modules (BoP, income, labor, trade, exchange rates, social
outcomes, national accounts, aggregates).

## Source
- **Name**: World Bank World Development Indicators (WDI)
- **URL**: https://datatopics.worldbank.org/world-development-indicators/
- **License**: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- **Retrieved**: 2026-05-12 (registry vintage)
- **Format**: bulk CSV (`WDICSV.csv` + `WDICountry.csv`), placed under
  `$DATA_ROOT/WorldBank/WDI_CSV/` — see the repo's `data/MANIFEST.md`

## Construction method
1. **Load**: each L-stage script (L00, L50, L55-L85) slices its indicator
   block out of the bulk CSV into `Technical/data/raw/`.
2. **Standardize**: P-stage scripts reshape to tidy country-year panels,
   harmonize country codes (ISO3), and align years.
3. **Compose**: P60 (master fiscal panel) and P98 (aggregates) outer-join the
   upstream panels on `country_code`/`year`.
4. **Export**: one single-sheet Excel per panel under `Output/Data/`.

Scripts are listed per series in `anu/series_registry.json`
(`construction.scripts`); per-series detail lives in
`Technical/docs/series/S0xx_DPR.md`.

## Transformations applied
- Indicator wide-to-long reshape (country x year rows)
- ISO3 country-code normalization, aggregate rows dropped
- Ratio recomputation on GDP denominators (formula-type series): ratios are
  recomputed from component series, never spliced
- Outer joins on country-year for composite panels (no inner-join data loss)

## Known issues
- WDI vintage filename is pinned in the L-stage scripts
  (`[2025.10.10] WDICSV.csv`); a different vintage requires a rename or edit
  (documented in `data/MANIFEST.md`).
- Coverage differs per panel (1960/1972/1990 start) depending on when WDI
  indicators begin; declared per series in the registry.
- S001 is a tier-2 intermediate: consumed by P40, not served directly.

## Validation
V01 checks series presence, count match against the registry, unit-family
bounds for `percent_gdp`/`percent_revenue` columns, declared-vs-actual
coverage, and non-null `country_code`/`year`.
