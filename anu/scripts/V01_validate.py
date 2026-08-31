#!/usr/bin/env python3
"""
V01: Validate built output against anu/series_registry.json.

Checks (template contract):
  1. series presence - every registry series has an output file
  2. count match     - built series count equals the registry count
  3. unit sanity     - values inside plausible bounds per unit family
  4. coverage        - actual date/year range vs the registry declaration
  5. required columns are non-null (country_code/year for panels, date for
     Treasury series)

Exits non-zero on any failure. Series the repo cannot yet rebuild
(US-history and Treasury-market site datasets before their modules run)
are reported as MISSING, not skipped: run P01 or the module pipelines first.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

ANU_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = ANU_ROOT.parent
REGISTRY = ANU_ROOT / "series_registry.json"

ID_COLS = ("country_code", "country_name", "year", "date", "record_date",
           "auction_month", "month")

# Site dataset locations (mirrors webapp/data_pipeline/build_cache.py)
US_SETS = {
    "us_tax_1913_2024": "Countries/US/Output/Enhanced_Analysis/us_historical_tax_trends_1913_2024.xlsx",
    "us_top_income_shares": "Countries/US/Output/Data/us_top_income_shares.xlsx",
    "us_government_expenditure": "Countries/US/Output/Data/us_government_expenditure.xlsx",
    "us_dina_distributional": "Countries/US/Output/Data/us_dina_distributional_data.xlsx",
    "us_federal_state_tax": "Countries/US/Output/Enhanced_Analysis/us_federal_state_tax_analysis.xlsx",
    "us_state_tax_estimates": "Countries/US/Output/Enhanced_Analysis/us_state_tax_estimates.xlsx",
    "us_tax_dist_2024": "Countries/US/Output/Enhanced_Analysis/us_tax_distribution_extended_2024.xlsx",
    "us_vs_oecd": "Countries/US/Output/Enhanced_Analysis/us_vs_oecd_tax_comparison.xlsx",
}
MSPD_OUT = Path("Analysis_Modules/MSPD/Output/Data")

# unit-family sanity bounds: (predicate, bound description)
UNIT_BOUNDS = [
    ("percent_gdp", (-5.0, 100.0)),
    ("percent_revenue", (-5.0, 120.0)),
    ("percent", (-30.0, 100.0)),
]


def read_frame(path: Path) -> pd.DataFrame:
    if path.suffix.lower() in (".xlsx", ".xls"):
        return pd.read_excel(path)
    return pd.read_csv(path, low_memory=False)


def resolve_output(entry: dict) -> Path | None:
    """Map a registry entry to its built file, or None if unknown location."""
    con = entry.get("construction", {})
    rel = con.get("output_file")
    if rel:
        for cand in (rel, rel.replace("Output/", "Outputs/", 1)):
            p = REPO_ROOT / cand
            if p.exists():
                return p
        return REPO_ROOT / rel  # canonical target even if missing
    site_key = con.get("site_key")
    if site_key and site_key in US_SETS:
        return REPO_ROOT / US_SETS[site_key]
    if site_key:
        return REPO_ROOT / MSPD_OUT / f"{site_key}.csv"
    return None


def obs_range(df: pd.DataFrame) -> tuple[str | None, str | None]:
    for c in ("year", "date", "record_date", "auction_month"):
        if c in df.columns:
            s = pd.Series(df[c]).dropna()
            if len(s):
                return str(s.min()), str(s.max())
    return None, None


def check_units(entry: dict, df: pd.DataFrame, problems: list[str]) -> None:
    units = str(entry.get("units", ""))
    metric_cols = [c for c in df.columns if c not in ID_COLS]
    if not metric_cols:
        return
    for family, (lo, hi) in UNIT_BOUNDS:
        if family in units:
            for c in metric_cols:
                s = pd.to_numeric(df[c], errors="coerce").dropna()
                if not len(s):
                    continue
                # skip wide-format year columns (e.g. a column literally named "1990")
                if re.fullmatch(r"(19|20)\d{2}", str(c)):
                    continue
                if s.min() < lo or s.max() > hi:
                    problems.append(
                        f"{entry['series_id']}: column '{c}' outside {family} bounds "
                        f"[{lo}, {hi}] (min={s.min()}, max={s.max()})")
            return


def check_nulls(entry: dict, df: pd.DataFrame, problems: list[str]) -> None:
    for c in ("country_code", "year", "date", "record_date"):
        if c in df.columns and df[c].isna().any():
            n = int(df[c].isna().sum())
            problems.append(f"{entry['series_id']}: required column '{c}' has {n} nulls")


def check_coverage(entry: dict, df: pd.DataFrame, problems: list[str]) -> None:
    declared = entry.get("coverage") or {}
    start, end = declared.get("start"), declared.get("end")
    if not start or not end:
        return
    actual_start, actual_end = obs_range(df)
    if actual_start is None:
        return
    norm = lambda x: str(x)[:7] if "-" in str(x) and len(str(x)) > 7 else str(x)[:4]
    if norm(actual_start) != norm(start) or norm(actual_end) != norm(end):
        problems.append(
            f"{entry['series_id']}: coverage {norm(actual_start)}..{norm(actual_end)} "
            f"!= declared {norm(start)}..{norm(end)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--series", nargs="*", default=None,
                    help="validate only these series IDs")
    args = ap.parse_args()

    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    entries = registry["series"]
    if args.series:
        entries = [e for e in entries if e["series_id"] in set(args.series)]

    problems: list[str] = []
    missing: list[str] = []
    built = 0

    for entry in entries:
        sid = entry["series_id"]
        path = resolve_output(entry)
        if path is None:
            problems.append(f"{sid}: no output location known for this entry")
            continue
        if not path.exists():
            missing.append(f"{sid}: {path.relative_to(REPO_ROOT)}")
            continue
        try:
            df = read_frame(path)
        except Exception as e:  # noqa: BLE001
            problems.append(f"{sid}: unreadable output ({e})")
            continue
        if df.empty:
            problems.append(f"{sid}: output is empty")
            continue
        built += 1
        check_units(entry, df, problems)
        check_nulls(entry, df, problems)
        check_coverage(entry, df, problems)

    total = len(entries)
    print(f"series in registry subset : {total}")
    print(f"series built and readable  : {built}")
    print(f"series missing             : {len(missing)}")
    if built != total:
        problems.append(f"count mismatch: {built} built vs {total} in registry")
    for m in missing:
        print(f"  MISSING {m}")
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for p in problems:
            print(f"  FAIL {p}")
        return 1
    print("\nV01: all checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
