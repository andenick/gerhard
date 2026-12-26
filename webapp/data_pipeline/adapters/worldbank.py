"""World Bank WDI adapter (no key required).

Docs: https://api.worldbank.org/v2/
Returns a tidy DataFrame (country_code, country_name, year, <indicator>).
"""
from __future__ import annotations

import requests
import pandas as pd

BASE = "https://api.worldbank.org/v2"

INDICATORS = {"S001": "GC.TAX.TOTL.GD.ZS", "S002": "GC.TAX.TOTL.GD.ZS", "S006": "GC.TAX.TOTL.GD.ZS"}


def fetch_indicator(indicator: str) -> pd.DataFrame:
    rows: list[dict] = []
    page = 1
    expected = None
    while True:
        r = requests.get(f"{BASE}/country/all/indicator/{indicator}",
                         params={"format": "json", "per_page": 20000, "page": page}, timeout=60)
        r.raise_for_status()
        js = r.json()
        if not isinstance(js, list) or len(js) != 2 or not isinstance(js[1], list):
            raise ValueError("Malformed World Bank response")
        meta, data = js
        signature = (int(meta["pages"]), int(meta["total"]), meta.get("lastupdated"))
        if int(meta["page"]) != page or not data or (expected and signature != expected):
            raise ValueError("Empty, repeated or inconsistent World Bank page")
        expected = signature
        for d in data:
            if d["indicator"]["id"] != indicator:
                raise ValueError("Unexpected World Bank indicator")
            # The API leaves countryiso3code blank for several income groups.
            # Keep those observations distinct without inventing ISO identifiers.
            country = d.get("country") or {}
            code = (d.get("countryiso3code") or "").strip()
            if not code:
                group = (country.get("id") or "").strip()
                if not group:
                    raise ValueError("Missing World Bank entity identifier")
                code = f"WB:{group}"
            rows.append({"country_code": code, "country_name": country.get("value"),
                         "year": int(d["date"]), "value": d.get("value")})
        if page == signature[0]:
            break
        if page > signature[0] or len(rows) >= signature[1]:
            raise ValueError("Inconsistent World Bank pagination")
        page += 1
    df = pd.DataFrame(rows)
    if len(df) != expected[1] or df.duplicated(["country_code", "year"]).any():
        raise ValueError("Incomplete or duplicate World Bank entity-year data")
    values = pd.to_numeric(df["value"], errors="raise")
    if not values.notna().any() or values.isin([float("inf"), float("-inf")]).any():
        raise ValueError("Missing or invalid World Bank indicator values")
    df["value"] = values
    return df


def fetch(series_id: str) -> pd.DataFrame:
    ind = INDICATORS.get(series_id)
    if not ind:
        raise ValueError(f"worldbank adapter has no indicator for {series_id}")
    return fetch_indicator(ind).rename(columns={"value": ind})
