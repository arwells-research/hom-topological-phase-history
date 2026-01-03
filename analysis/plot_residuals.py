#!/usr/bin/env python3
"""
Generate residual plots per curve.

Reads residual CSVs produced by analysis/residuals.py:
  outputs/phase1/residuals/*_residuals.csv

Writes:
  figures/residuals/<CURVE>_residuals.png
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


def _read_resid_csv(path: Path) -> dict[str, np.ndarray]:
    with path.open("r", newline="") as f:
        r = csv.DictReader(f)
        rows = list(r)
    if not rows:
        raise ValueError(f"Empty CSV: {path}")

    def col(name: str) -> np.ndarray:
        if name not in rows[0]:
            raise ValueError(f"Missing column '{name}' in {path}. Found={list(rows[0].keys())}")
        return np.array([float(x[name]) for x in rows], dtype=float)

    return {
        "tau_ps": col("tau_ps"),
        "r_overlap": col("resid_overlap_hz"),
        "r_sector": col("resid_sector_hz"),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--resid-dir", required=True, help="Directory with *_residuals.csv files")
    ap.add_argument("--out-dir", default="figures/residuals", help="Output directory for PNGs")
    args = ap.parse_args()

    resid_dir = Path(args.resid_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(resid_dir.glob("*_residuals.csv"))
    if not files:
        raise SystemExit(f"No *_residuals.csv files found in {resid_dir}")

    for p in files:
        d = _read_resid_csv(p)
        tau = d["tau_ps"]
        ro = d["r_overlap"]
        rs = d["r_sector"]

        curve = p.stem.replace("_residuals", "")
        fig_path = out_dir / f"{curve}_residuals.png"

        plt.figure()
        plt.axhline(0.0, linewidth=1.0)
        plt.plot(tau, ro, linestyle="-", label="residual: overlap")
        plt.plot(tau, rs, linestyle="-", label="residual: sector")
        plt.xlabel("Centered delay τ (ps)")
        plt.ylabel("Residual (Hz): data − model")
        plt.title(f"{curve}: residuals")
        plt.legend()
        plt.tight_layout()
        plt.savefig(fig_path, dpi=200)
        plt.close()

        print(f"[OK] wrote {fig_path}")


if __name__ == "__main__":
    main()