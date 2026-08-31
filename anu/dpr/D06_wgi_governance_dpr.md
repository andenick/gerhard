# D06: Worldwide Governance Indicators Panel — Data Provenance Record

## What this covers
S024: the six Worldwide Governance Indicators (voice/accountability, political
stability, government effectiveness, regulatory quality, rule of law, control
of corruption) as a country-year panel.

## Source
- **Name**: World Bank Worldwide Governance Indicators (WGI)
- **URL**: https://www.worldbank.org/en/publication/worldwide-governance-indicators
- **License**: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- **Retrieved**: 2026-05-12 (registry vintage)
- **Format**: WGI bulk download (Excel/CSV) via the WDI bulk layout

## Construction method
1. **L100** extracts the six WGI indicator blocks from the WDI/WGI source.
2. **P110** integrates into a country-year panel with estimate columns.

## Transformations applied
- Indicator reshape; estimate columns retained
- Country-code normalization

## Known issues
- WGI publishes with a lag; coverage ends 2023 in the current vintage.

## Validation
V01 checks presence, coverage (1996-2023), index bounds (-2.5..2.5 is the
source's stated range; the unit family maps to "index" and is not bound-checked
numerically), non-null keys.
