# Reproducing Gerhard Data

## Prerequisites
- Python 3.10+
- `pip install -r ../requirements.txt` (this package)
- For the full panel pipeline also install the repo root
  `requirements.txt` (it adds the pipeline's dependencies)
- Internet access; a free FRED API key for the yield-curve and monetary
  fetchers

## Script inventory

| Script | What it does | Key needed | Output |
|--------|--------------|-----------|--------|
| `L01_fetch_treasury_mts.py` | MTS receipts/outlays (Fiscal Data API) | no | `data/raw/treasury/mts_receipts_outlays.csv` |
| `L02_fetch_treasury_mspd.py` | Five MSPD tables, 2001+ (Fiscal Data API) | no | `data/raw/treasury/mspd/*.csv` |
| `L03_fetch_debt_to_penny.py` | Daily debt outstanding | no | `data/raw/treasury/debt_to_penny.csv` |
| `L04_fetch_avg_interest_rates.py` | Avg interest rates by security type | no | `data/raw/treasury/avg_interest_rates.csv` |
| `L05_fetch_yield_curves.py` | 19 FRED yield-curve series | `FRED_API_KEY` | `data/raw/treasury/yield_curve_daily.csv` |
| `L06_fetch_fred_monetary.py` | 10 FRED monetary/policy series | `FRED_API_KEY` | `data/raw/treasury/us_monetary_raw.csv` |
| `L07_fetch_treasury_auctions.py` | Treasury auction results | no | `data/raw/treasury/treasury_auctions.csv` |
| `L08_fetch_worldbank_indicators.py` | WB fiscal indicators API lane | no | `data/raw/worldbank/*.csv` |
| `P01_construct_panels.py` | Runs the repo pipeline (L+P stages) for the 28 registry panels | no (needs `DATA_ROOT`) | `Output/Data/*.xlsx` per registry |
| `V01_validate.py` | Validates output against `series_registry.json` | no | exit code |

## Run order

```bash
# 1. raw fetches (any order; each is independent)
python L01_fetch_treasury_mts.py
python L02_fetch_treasury_mspd.py
python L03_fetch_debt_to_penny.py
python L04_fetch_avg_interest_rates.py
python L05_fetch_yield_curves.py            # needs FRED_API_KEY
python L06_fetch_fred_monetary.py           # needs FRED_API_KEY
python L07_fetch_treasury_auctions.py
python L08_fetch_worldbank_indicators.py

# 2. panel construction
python P01_construct_panels.py              # needs DATA_ROOT for WDI bulk

# 3. validation
python V01_validate.py
```

Smoke-testing: every fetcher accepts `--limit N` (or `--max-pages N`) to cap
the pull while proving the code path.

## What you get

- `data/raw/` — verbatim public-source downloads (CSV)
- `Output/Data/` (repo root, after P01) — one single-sheet Excel per registry
  panel, matching `Technical/series_registry.json` output paths
- `V01_validate.py` — non-zero exit on any registry-contract failure

## API keys

Only FRED requires a key (free): https://fred.stlouisfed.org/docs/api/api_key.html
— set `FRED_API_KEY`. Treasury Fiscal Data and the World Bank API are key-free.

## Bulk sources

The WDI-dependent panels need the World Bank WDI bulk CSV and the IMF WEO
database under `$DATA_ROOT`; see the repo root `data/MANIFEST.md` for exact
layout. `P01_construct_panels.py` checks `DATA_ROOT` before running.

## Known gaps (honest inventory)

- **TR01-TR09** (Treasury-market duration/QE analyses): the analysis module
  that computes them is not yet extracted into this repo. Raw MSPD fetch
  (L02) and the S026 panel (P115) ship; the nine derived datasets do not.
  See `../dpr/D12_treasury_market_module_dpr.md`.
- **US05/US06** (federal/state panels): state & local inputs are manual
  downloads (see `data/MANIFEST.md` optional inputs).
