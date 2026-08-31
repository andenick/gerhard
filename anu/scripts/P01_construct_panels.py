#!/usr/bin/env python3
"""
P01: Construct the site panels via the repository's DAG pipeline.

The panel-construction logic (30+ P-stage scripts) already ships in this repo
under Technical/src/pipeline/ and is driven by Technical/src/run_pipeline.py.
Rather than duplicate it, this script orchestrates it:

    1. checks that the bulk source data is reachable via DATA_ROOT
       (see data/MANIFEST.md for what to download);
    2. runs the pipeline's L and P stages in dependency order;
    3. points you at V01_validate.py to verify the result.

If you only want the API-sourced Treasury/FRED/WorldBank series, the L0x
fetchers in this directory already cover them without DATA_ROOT.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
RUNNER = REPO_ROOT / "Technical" / "src" / "run_pipeline.py"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skip-load", action="store_true",
                    help="skip the L stage (reuse raw data already under Technical/data/raw)")
    ap.add_argument("--dry-run", action="store_true",
                    help="show the pipeline plan without running it")
    args = ap.parse_args()

    if not RUNNER.exists():
        print(f"pipeline runner not found at {RUNNER.relative_to(REPO_ROOT)}")
        return 2

    data_root = os.environ.get("DATA_ROOT", "").strip()
    if not data_root and not args.skip_load:
        print("DATA_ROOT is not set. The WDI-dependent panels need the World Bank")
        print("bulk CSV under $DATA_ROOT/WorldBank/WDI_CSV/ (see data/MANIFEST.md).")
        print("Set DATA_ROOT, or rerun with --skip-load if raw data is already in place.")
        return 2
    if data_root:
        print(f"DATA_ROOT = {data_root}")

    cmd = [sys.executable, str(RUNNER)]
    if args.dry_run:
        cmd.append("--dry-run")
    if args.skip_load:
        cmd += ["--skip", "L"]

    print("running:", " ".join(cmd), "\n")
    proc = subprocess.run(cmd, cwd=str(REPO_ROOT))
    if proc.returncode != 0:
        print(f"\npipeline exited non-zero ({proc.returncode})")
        return proc.returncode

    print("\nPanels written under Output/ (see Technical/series_registry.json")
    print("output_file fields). Verify with:")
    print("    python anu/scripts/V01_validate.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
