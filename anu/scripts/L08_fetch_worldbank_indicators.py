#!/usr/bin/env python3
"""
L08: Fetch fiscal indicators from the World Bank indicators API (no key).

Adapted from the site's World Bank adapter into a standalone replication
script. This is the API lane: enough to reproduce the headline tax-revenue
indicators for the live-refresh series. The full 202-country panels are built
from the WDI bulk CSV via the main pipeline (see scripts/README.md), because
many of the indicators the panels carry are only practical to pull in bulk.

Output: anu/data/raw/worldbank/<indicator>.csv
Serves: S001/S002 (tax revenue indicators), S006 context
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import requests

BASE = "https://api.worldbank.org/v2"

# Headline fiscal indicators used by the live-refresh lane
INDICATORS = {
    "GC.TAX.TOTL.GD.ZS": "Tax revenue (% of GDP)",
    "GC.XPN.TOTL.GD.ZS": "Expense (% of GDP)",
    "GC.REV.XGRT.GD.ZS": "Revenue excluding grants (% of GDP)",
    "GC.DOD.TOTL.GD.ZS": "Central government debt, total (% of GDP)",
}

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "worldbank"


def fetch_indicator(indicator: str, max_pages: int | None = None) -> pd.DataFrame:
    rows: list[dict] = []
    page = 1
    while True:
        r = requests.get(
            f"{BASE}/country/all/indicator/{indicator}",
            params={"format": "json", "per_page": 20000, "page": page},
            timeout=60,
        )
        r.raise_for_status()
        js = r.json()
        if not isinstance(js, list) or len(js) < 2 or js[1] is None:
            break
        meta, data = js[0], js[1]
        for d in data:
            rows.append({
                "country_code": (d.get("countryiso3code") or "").strip(),
                "country_name": (d.get("country") or {}).get("value"),
                "year": int(d["date"]) if d.get("date") else None,
                "value": d.get("value"),
            })
        if page >= meta.get("pages", 1):
            break
        if max_pages is not None and page >= max_pages:
            print(f"  reached --max-pages {max_pages}; stopping early.")
            break
        page += 1
        time.sleep(0.3)
    df = pd.DataFrame(rows).dropna(subset=["year"])
    if not df.empty:
        df["year"] = df["year"].astype(int)
    return df


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--indicators", nargs="*", default=list(INDICATORS),
                    help="subset of indicator codes to fetch")
    ap.add_argument("--max-pages", type=int, default=None,
                    help="stop each indicator after N pages (smoke test)")
    args = ap.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rc = 0
    for indicator in args.indicators:
        label = INDICATORS.get(indicator, "")
        print(f"L08 fetching {indicator} ({label}) ...")
        try:
            df = fetch_indicator(indicator, max_pages=args.max_pages)
        except requests.RequestException as e:
            print(f"  network error: {e}")
            rc = 1
            continue
        if df.empty:
            print("  no rows returned")
            rc = 1
            continue
        out = RAW_DIR / f"{indicator.replace('.', '_')}.csv"
        df.to_csv(out, index=False)
        print(f"  saved {out} ({len(df)} rows, "
              f"{int(df['year'].min())}..{int(df['year'].max())})")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
