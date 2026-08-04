# Gerhard -- Project Index

An inventory of what this repository actually ships. Counts are taken from the
tracked file list (`git ls-files`), so they describe the published tree — not a
local working copy.

> **Code-only release.** Data trees (`Output/`, `Countries/`, `Inputs/`,
> `Technical/data/`) and generated indexes are **not** published here. They are
> produced by running the pipeline against your own `DATA_ROOT` — see
> `data/MANIFEST.md`.

**Tracked files: 433.**

---

## Root files (12)

| File | Purpose |
|------|---------|
| `README.md` | Project overview, setup, API keys, quick start |
| `LICENSE` | MIT (code) + CC BY 4.0 (data and documentation) |
| `LICENSES.md` | Which licence covers which part of the repository |
| `CITATION.cff` | Machine-readable citation metadata |
| `PROJECT_INDEX.md` | This file -- inventory of the published tree |
| `FISCAL_DATA_SOURCES.md` | Data source catalog |
| `EXECUTIVE_SUMMARY.md` | Global insights and key findings |
| `requirements.txt` | Python dependencies |
| `requirements-experimental.txt` | Optional dependencies for `Technical/src/experimental/` |
| `.env.example` | Environment variable template |
| `.gitignore`, `.gitleaks.toml` | Publication hygiene configuration |

`data/MANIFEST.md` is the authoritative list of source datasets, their public
download URLs, and the expected layout under `DATA_ROOT`.

---

## Technical/ (355 files)

### Technical/src/pipeline/ (117 files) -- the current pipeline

The DAG-driven pipeline. Scripts are named by **stage letter** — `L`oad,
`E`xplore, `P`rocess, `A`nalyze, `V`isualize, `R`eport (the "L/E/P/A/V/R" stage
convention used throughout this repository) — plus a two- or three-digit number,
e.g. `L00_download_worldbank_tax.py`, `P00_standardize_tax_data.py`.

| Stage directory | Files |
|-----------------|-------|
| `L_load/` | 26 |
| `P_process/` | 29 |
| `E_explore/` | 3 |
| `A_analyze/` | 36 |
| `V_visualize/` | 18 |
| `_registry.py`, `__init__.py` | 2 |

`Technical/src/run_pipeline.py` discovers these through `_registry.py` and runs
them in dependency order. `run_pipeline.py --dry-run` prints the full plan.

### Technical/src/integrated_fiscal/ (64 files)

63 numbered `A##` econometric analyses of the integrated fiscal panel, plus their
own `run_all.py` driver. Run independently of the `L/E/P/A/V/R` pipeline.

### Technical/src/ (46 top-level scripts)

Older single-purpose scripts that predate the pipeline and have not yet been
migrated into it. Still functional; several are the only implementation of their
step. Grouped roughly:

- **Orchestration / checks**: `run_pipeline.py`, `check_data.py`, `validate_data.py`
- **Country infrastructure**: `build_country_infrastructure.py`, `collect_country_data.py`, `analyze_countries.py`, `generate_country_reports.py`
- **Downloads**: `download_worldbank_expenditure.py`, `download_eurostat_gfs.py`, `download_wid_data.py`, `download_us_dina.py`, `download_imf_gfs.py`, `download_oecd_revenue.py`, `download_oecd_cofog.py`
- **Analysis**: `analyze_expenditure_patterns.py`, `analyze_historical_trends.py`, `analyze_public_debt.py`, `calculate_fiscal_balances.py`, `create_integrated_fiscal_analysis.py`, `create_cross_country_comparisons.py`
- **Integration**: `integrate_expenditure_data.py`, `integrate_us_dina.py`, `integrate_wid_data.py`, `integrate_with_countries.py`

### Technical/src/utils/ (5 modules)

`config.py` (configuration loader), `paths.py` (path management), `data_io.py`,
`logging_setup.py`, `__init__.py`.

### Technical/src/experimental/ (11 files, 10 scripts -- untested)

`interactive_dashboard.py`, `fiscal_api.py`, `ml_fiscal_forecasting.py`,
`policy_simulation.py`, `advanced_visualizations.py`, `subnational_analysis.py`,
`multilingual_mobile.py`, `fiscal_regime_historical_collector.py`,
`fiscal_regime_news_collector.py`, `run_historical_collection.py`.

Not covered by the test suite. Several require dependencies that are **not** in
`requirements.txt` — see `requirements-experimental.txt`.

### Technical/src/_archived/ (9 files)

Superseded scripts, retained for reference only. **Not part of the current
pipeline.**

- `_archived/download_imf_gfs.py`, `_archived/download_oecd_revenue_stats.py`
- `_archived/pre_framework/` (7 files) -- the pre-pipeline linear workflow
  (`download_tax_data.py`, `fetch_us_tax_data.py`, `process_tax_data.py`,
  `analyze_tax_burden.py`, `visualize_tax_burden.py`,
  `generate_latex_reports.py`) plus a `MANIFEST.md` mapping each to its pipeline
  replacement.

### Technical/tests/ (14 files)

`conftest.py`, `__init__.py`, and 12 test modules: `test_registry.py`,
`test_generated_artifacts.py`, `test_country_structure.py`, `test_data_quality.py`,
`test_excel_compliance.py`, `test_no_hardcoded_paths.py`, `test_panel_coverage.py`,
`test_panel_integrity.py`, `test_pipeline_imports.py`, `test_pipeline_runner.py`,
`test_reference_values.py`, `test_us_enhanced_analysis.py`.

Many assert against generated data trees that are not published. On a fresh
clone those tests **skip**; only the data-independent tests run.

### Technical/docs/ (56 files)

- 9 top-level documents, including `COFOG_TAXONOMY.md`, `COFOG_MAPPING.md`,
  `FISCAL_COMPARABILITY_GUIDE.md`, `GLOBAL_EXPENDITURE_ANALYSIS.md`,
  `METHODOLOGY_AND_LIMITATIONS_ANALYSIS.md`, and four LaTeX report sources.
- `docs/series/` (30 files) -- one data-provenance record per registered series.
- `docs/figures/` (17 files) -- one figure-provenance record per published figure.

### Technical/research/ (28 files)

One research JSON per series: methodology summary, citations, source notes.

### Technical/explorer/ (2 files)

`app.py` -- a Plotly Dash explorer for the series registry -- and
`series_catalog.json`. Requires generated panel data; see the file header.

### Technical/ other

- `Technical/README.md` -- the technical guide.
- `Technical/series_registry.json` -- the 28-series registry (single source of truth).
- `Technical/configs/config.yaml` -- central configuration.

---

## webapp/ (63 files)

FastAPI + Plotly site over a Parquet cache built from the series registry.

| Path | Files | Contents |
|------|-------|----------|
| `webapp/app/` | 19 | FastAPI application, routers, services, templates |
| `webapp/content/` | 21 | Authored narrative pages |
| `webapp/data_pipeline/` | 9 | Cache builder, live-source adapters, refresh CLI, validators |
| `webapp/deploy/` | 8 | Container and reverse-proxy configuration |
| `webapp/tests/` | 3 | Application tests |
| `webapp/README.md`, `requirements.txt`, `.gitignore` | 3 | |

---

## Analysis_Modules/ (2 files)

`NA_Income_Tax/` -- a North American income-tax cyclicality analysis script and
its LaTeX report source.

---

## data/ (1 file)

`data/MANIFEST.md` only. The directory is otherwise a placeholder for the source
data you supply via `DATA_ROOT`; nothing else in it is published.
