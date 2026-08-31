#!/usr/bin/env python3
"""
L02: Fetch US Treasury Monthly Statement of the Public Debt (MSPD) tables.

Adapted from the pipeline loader (Technical/src/pipeline/L_load/L105_*).
Source is the public US Treasury Fiscal Data API (no key required).

Output: anu/data/raw/treasury/mspd/<table>.csv (five tables)
Serves: S026 (MSPD Panel) and the Treasury-market site datasets (TR01-TR09)
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import requests

BASE_URL = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/"
            "v1/debt/mspd")

TABLES = {
    "mspd_table_1": "Summary of Treasury Securities Outstanding",
    "mspd_table_3_market": "Marketable Securities Detail",
    "mspd_table_3_nonmarket": "Non-Marketable Securities Detail",
    "mspd_table_4": "Historical Debt Outstanding",
    "mspd_table_5": "STRIPS Detail",
}

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "treasury" / "mspd"


def fetch_table(table_name: str, start_date: str = "2001-01-01",
                page_size: int = 10000, max_records: int | None = None):
    """Fetch a complete MSPD table with pagination."""
    url = f"{BASE_URL}/{table_name}"
    all_records: list[dict] = []
    page = 1
    while True:
        params = {
            "page[number]": page,
            "page[size]": page_size,
            "filter": f"record_date:gte:{start_date}",
            "sort": "record_date",
        }
        try:
            response = requests.get(url, params=params, timeout=60)
            if response.status_code != 200:
                print(f"  {table_name} page {page}: HTTP {response.status_code}; stopping.")
                break
            data = response.json()
            records = data.get("data", [])
            total = data.get("meta", {}).get("total-count", 0)
            all_records.extend(records)
            print(f"  {table_name}: page {page}, {len(all_records)}/{total}")
            if not records or len(all_records) >= total:
                break
            if max_records is not None and len(all_records) >= max_records:
                print(f"  reached --limit {max_records}; stopping early.")
                break
            page += 1
            time.sleep(0.5)
        except requests.RequestException as e:
            print(f"  network error on {table_name} page {page}: {e}; stopping.")
            break
    return all_records


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", default="2001-01-01",
                    help="record_date lower bound (YYYY-MM-DD)")
    ap.add_argument("--limit", type=int, default=None,
                    help="stop each table after N records (smoke test)")
    ap.add_argument("--tables", nargs="*", default=list(TABLES),
                    help="subset of tables to fetch")
    args = ap.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rc = 0
    for table_name in args.tables:
        print(f"L02 fetching {table_name} ({TABLES.get(table_name, '')}) ...")
        records = fetch_table(table_name, start_date=args.start, max_records=args.limit)
        if not records:
            print(f"  no data retrieved for {table_name}")
            rc = 1
            continue
        df = pd.DataFrame(records)
        out = RAW_DIR / f"{table_name}.csv"
        df.to_csv(out, index=False)
        print(f"  saved {out} ({len(df)} records)")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
