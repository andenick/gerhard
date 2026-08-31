#!/usr/bin/env python3
"""
L07: Fetch US Treasury auction results.

Adapted from the pipeline loader (Technical/src/pipeline/L_load/L115_*).
Source is the public US Treasury Fiscal Data API (no key required). The v2
endpoint is tried first; the v1 mirror is the documented fallback.

Output: anu/data/raw/treasury/treasury_auctions.csv
Serves: S028 (Treasury Auction Panel)
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import requests

URLS = [
    ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/"
     "v2/accounting/od/auctions_query"),
    ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/"
     "v1/accounting/od/auctions_query"),
]

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "treasury"


def fetch_paginated(url: str, page_size: int = 10000, max_records: int | None = None):
    all_records: list[dict] = []
    page = 1
    while True:
        params = {"page[number]": page, "page[size]": page_size}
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
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print("L07 fetching Treasury auction results from Fiscal Data...")
    records: list[dict] = []
    used_url = None
    for url in URLS:
        records = fetch_paginated(url, max_records=args.limit)
        if records:
            used_url = url
            break
    if not records:
        print("No auction data retrieved (tried v2 then v1 endpoints).")
        return 1
    df = pd.DataFrame(records)
    out = RAW_DIR / "treasury_auctions.csv"
    df.to_csv(out, index=False)
    print(f"saved {out} ({len(df)} records, endpoint {used_url})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
