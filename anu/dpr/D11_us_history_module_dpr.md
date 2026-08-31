# D11: US History Module — Data Provenance Record

## What this covers
The eight US-history site datasets (US01-US08): the 1913-2024 historical tax
trends, top income shares, government expenditure, DINA distributional data,
federal/state tax analysis, state tax estimates, the 2024 tax distribution,
and the US-vs-OECD comparison.

## Source
- **Name**: US DINA (Piketty-Saez-Zucman distributional national accounts),
  IRS Statistics of Income, OMB historical tables, OECD Revenue Statistics
- **URL**: https://gabriel-zucman.eu/usdina/ (DINA workbooks);
  https://www.irs.gov/statistics (SOI);
  https://www.whitehouse.gov/omb/historical-tables/ (OMB);
  https://www.oecd.org/en/topics/sub-issues/tax-policy.html (OECD)
- **License**: see each source's terms; US DINA files are provided for
  research use with attribution. US federal sources are public domain.
- **Retrieved**: 2026-08-04 (module regeneration vintage)
- **Format**: Excel workbooks, downloaded manually (see repo
  `data/MANIFEST.md`, optional-inputs section)

## Construction method
1. **Extract**: `Technical/src/extract_dina_tables.py` parses the DINA
   workbooks (PSZ2022 distributional and macro series).
2. **Enhance**: `Technical/src/enhance_us_analysis.py` merges IRS/OMB/OECD
   extracts and writes the Enhanced_Analysis outputs.
3. **Integrate**: `Technical/src/integrate_expenditure_data.py` builds the
   expenditure dataset.
4. The site's cache builder (`webapp/data_pipeline/build_cache.py`) caches
   these eight files for the US-history section.

## Transformations applied
- Percentile-share extraction from DINA sheets
- Year-keyed merges across sources
- Effective-tax-rate computation by percentile (documented in the module)

## Known issues
- The state & local tax panel is NOT fetched automatically at build time —
  it requires the Census/BEA extracts described in the repo's
  `data/MANIFEST.md` optional-inputs section; the site notes this honestly.
- Top income shares and DINA data currently end 2020 (source vintage).

## Validation
V01 checks presence of all eight files, coverage vs the registry (e.g.
US01: 1913-2024, US02: 1913-2020), and non-null year keys.
