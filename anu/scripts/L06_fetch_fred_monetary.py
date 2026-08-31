#!/usr/bin/env python3
"""
L06: Fetch US monetary aggregates and policy rates from FRED.

Adapted from the pipeline loader (Technical/src/pipeline/L_load/L111_*).
REQUIRES a free FRED API key: set the FRED_API_KEY environment variable
(https://fred.stlouisfed.org/docs/api/api_key.html).

Output: anu/data/raw/treasury/us_monetary_raw.csv
Serves: S025 (US Monetary Panel)
"""
from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

import pandas as pd
import requests

FRED_URL = "https://api.stlouisfed.org/fred/series/observations"

FRED_SERIES = {
    "M1SL": "M1 Money Stock",
    "M2SL": "M2 Money Stock",
    "BOGMBASE": "Monetary Base",
    "WALCL": "Fed Total Assets",
    "WTREGEN": "Fed Treasury Holdings",
    "FEDFUNDS": "Effective Fed Funds Rate",
    "SOFR": "SOFR Rate",
    "DPRIME": "Bank Prime Rate",
    "TOTRESNS": "Total Reserves",
    "EXCSRESNS": "Excess Reserves",
}

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "treasury"


def fetch_fred(series_id: str, api_key: str, start: str = "1950-01-01") -> pd.DataFrame:
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "observation_start": start,
    }
    try:
        response = requests.get(FRED_URL, params=params, timeout=30)
        if response.status_code != 200:
            print(f"  {series_id}: HTTP {response.status_code}")
            return pd.DataFrame()
        observations = response.json().get("observations", [])
        df = pd.DataFrame(observations)
        if len(df) > 0:
            df["value"] = pd.to_numeric(df["value"], errors="coerce")
            df = df[["date", "value"]].rename(columns={"value": series_id})
        return df
    except requests.RequestException as e:
        print(f"  error fetching {series_id}: {e}")
        return pd.DataFrame()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", default="1950-01-01")
    args = ap.parse_args()

    api_key = os.environ.get("FRED_API_KEY", "").strip()
    if not api_key:
        print("FRED_API_KEY is not set. Get a free key at "
              "https://fred.stlouisfed.org/docs/api/api_key.html and export it.")
        return 2

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    frames: dict[str, pd.DataFrame] = {}
    for series_id, description in FRED_SERIES.items():
        print(f"L06 fetching {series_id} ({description}) ...")
        df = fetch_fred(series_id, api_key, start=args.start)
        if not df.empty:
            frames[series_id] = df.set_index("date")[series_id]
        time.sleep(0.4)

    if not frames:
        print("No monetary series retrieved.")
        return 1
    panel = pd.DataFrame(frames).sort_index()
    panel.index.name = "date"
    out = RAW_DIR / "us_monetary_raw.csv"
    panel.to_csv(out)
    print(f"saved {out} ({len(panel)} rows x {panel.shape[1]} series, "
          f"{panel.index.min()} .. {panel.index.max()})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
