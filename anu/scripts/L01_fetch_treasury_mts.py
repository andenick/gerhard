#!/usr/bin/env python3
"""
L01: Fetch US Monthly Treasury Statement (MTS) receipts and outlays.

Adapted from the pipeline loader (Technical/src/pipeline/L_load/L106_*) into a
standalone replication script: no project imports, writes relative to this
package. Source is the public US Treasury Fiscal Data API (no key required).

Output: anu/data/raw/treasury/mts_receipts_outlays.csv
Serves: S022 (US Monthly Treasury Statement Panel)
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import requests

URL = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/"
       "v1/accounting/mts/mts_table_4")

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "treasury"


def fetch_paginated(url: str, page_size: int = 10000, max_records: int | None = None):
    """Fetch all records from a Fiscal Data endpoint with pagination."""
    all_records: list[dict] = []
    page = 1
    while True:
        params = {"page[number]": page, "page[size]": page_size, "sort": "record_date"}
        try:
            r = requests.get(url, params=params, timeout=60)
            if r.status_code != 200:
                print(f"  HTTP {r.status_code} on page {page}; stopping.")
                break
            data = r.json()
            records = data.get("data", [])
            total = data.get("meta", {}).get("total-count", 0)
            all_records.extend(records)
            print(f"  page {page}: {len(all_records)}/{total}")
            if not records or len(all_records) >= total:
                break
            if max_records is not None and len(all_records) >= max_records:
                print(f"  reached --limit {max_records}; stopping early.")
                break
            page += 1
            time.sleep(0.5)
        except requests.RequestException as e:
            print(f"  network error on page {page}: {e}; stopping.")
            break
    return all_records


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=None,
                    help="stop after N records (smoke test)")
    args = ap.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"L01 fetching MTS table 4 from Fiscal Data...")
    records = fetch_paginated(URL, max_records=args.limit)
    if not records:
        print("No MTS data retrieved.")
        return 1
    df = pd.DataFrame(records)
    out = RAW_DIR / "mts_receipts_outlays.csv"
    df.to_csv(out, index=False)
    print(f"saved {out} ({len(df)} records)")
    if "record_date" in df.columns:
        print(f"  date range: {df['record_date'].min()} .. {df['record_date'].max()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
