#!/usr/bin/env python3
"""
Phase-2 runner (Attosecond FIG2) – minimal I/O adapter.

- Loads fig2a/fig2b/fig2c
- Writes them as CSVs matching the Ehrhardt format:
    tau_ps, coincidence_hz
- (Optional) calls existing Phase-1′ pipeline pieces on the converted CSVs

No model code is modified by this script.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

import pandas as pd

# Ensure repo root is on sys.path so we can import analysis/* as a module
REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from analysis.load_attosec_fig2 import load_fig2  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-root", default="data/raw/attosecond_hom", help="Directory containing fig2a/fig2b/fig2c (no ext)")
    ap.add_argument("--out-root", default="data/processed/attosecond_hom", help="Where to write converted CSVs")
    ap.add_argument("--run-phase1-tools", action="store_true",
                    help="If set, run existing Phase-1′ pipeline scripts against converted CSVs (expects Ehrhardt-style entrypoints).")
    args = ap.parse_args()

    raw_root = Path(args.raw_root)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    stems = ["fig2a", "fig2b", "fig2c"]

    minima = []
    for stem in stems:
        r = load_fig2(stem, raw_root)
        df = r.df
        out_csv = out_root / f"{stem.upper()}.csv"  # e.g., FIG2A.csv
        df.to_csv(out_csv, index=False)

        ymin = float(df["coincidence_hz"].min())
        tau_at_min = float(df.loc[df["coincidence_hz"].idxmin(), "tau_ps"])
        minima.append((stem, ymin, tau_at_min, len(df), out_csv, r.series_shape, r.tau_series_index, r.y_series_index))

    minima.sort(key=lambda t: t[1])

    print("Phase-2 FIG2 converted CSVs written:")
    for stem, ymin, tau_min, n, out_csv, shp, ti, yi in minima:
        print(f"  {stem}: min={ymin:.6g} at tau={tau_min:.6g} ps (n={n}) -> {out_csv} | raw_series_shape={shp} tau_i={ti} y_i={yi}")

    print(f"\nANCHOR (deepest dip among commensurate curves) = {minima[0][0]}  ->  {minima[0][4].name}")

    if not args.run_phase1_tools:
        return

    # OPTIONAL: If your Phase-1′ scripts accept a data-root of CSVs, call them here.
    # Adjust these commands to match your repo's actual entrypoints.
    # Example assumes you can point repro.sh at a directory of CSVs.
    cmd = ["./tools/repro.sh", "--data-root", str(out_root)]
    print("\nRunning:", " ".join(cmd))
    subprocess.check_call(cmd)


if __name__ == "__main__":
    main()