# Gerhard — Anu Replication Package

Self-contained replication layer for the data behind the Gerhard public
finance site. It documents every series the site serves, where each number
comes from, and how to reproduce the fetch-and-build chain from public
sources only.

## Layout

```
anu/
  series_registry.json   the data contract: 45 series/datasets the site serves
  scripts/               fetchers (L0x), panel orchestrator (P01), validator (V01)
  dpr/                   Data Provenance Records (per series family / source)
  data/                  produced by the scripts (gitignored)
    raw/                 raw public-source downloads
    processed/           intermediate
    final/               final validated output
  requirements.txt       minimal Python dependencies for this package
```

## Series coverage

`series_registry.json` lists all 45 datasets the site serves:

- **S001-S028** — the registry panels (World Bank WDI fiscal panels, WID.world
  inequality, IMF WEO, US Treasury MTS/interest-rates/MSPD/auctions, WGI
  governance, FRED monetary and yield curves). Built by the repository's
  pipeline under `Technical/src/pipeline/`.
- **US01-US08** — the US-history site datasets (1913-2024 tax trends, DINA
  distributional data, income shares, federal/state analysis). Built by the
  US country module.
- **TR01-TR09** — the Treasury-market site datasets (duration comparisons, QE
  timelines, outstanding summaries). Produced by the MSPD analysis module,
  which is **not yet extracted into this repo** (TODO — see
  `dpr/D12_treasury_market_module_dpr.md`).

## Reproduce

See `scripts/README.md` for the full run order. Quick start:

```bash
pip install -r anu/requirements.txt

# key-free API sources (no setup beyond internet):
python anu/scripts/L01_fetch_treasury_mts.py        # MTS receipts/outlays
python anu/scripts/L02_fetch_treasury_mspd.py       # MSPD tables
python anu/scripts/L03_fetch_debt_to_penny.py       # daily debt outstanding
python anu/scripts/L04_fetch_avg_interest_rates.py  # avg interest rates
python anu/scripts/L07_fetch_treasury_auctions.py   # auction results
python anu/scripts/L08_fetch_worldbank_indicators.py  # WB fiscal indicators

# FRED sources (free API key required):
export FRED_API_KEY=...          # https://fred.stlouisfed.org/docs/api/api_key.html
python anu/scripts/L05_fetch_yield_curves.py
python anu/scripts/L06_fetch_fred_monetary.py

# full panel construction (needs WDI bulk CSV under $DATA_ROOT — see data/MANIFEST.md):
python anu/scripts/P01_construct_panels.py

# verify output against the registry contract:
python anu/scripts/V01_validate.py
```

## Data policy

- Public sources only (World Bank, IMF, WID.world, US Treasury, FRED, IRS,
  OMB, OECD, US DINA). No private or internal datasets.
- No synthetic data, placeholders, or approximations. If a value is missing,
  it stays missing.
- Provenance per series family is documented in `dpr/`; per-series DPRs also
  live at `Technical/docs/series/S0xx_DPR.md` in this repo.
