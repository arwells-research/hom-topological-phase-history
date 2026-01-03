#!/usr/bin/env python3
"""
Generate overlay plots: data + both model predictions, per curve.

Reads prediction CSVs produced by analysis/predict_others.py:
  outputs/phase1/predictions/*_pred.csv

Writes:
  figures/dips_overlay/<CURVE>_overlay.png
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


def _read_pred_csv(path: Path) -> dict[str, np.ndarray]:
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
        "C_obs": col("coincidence_hz"),
        "C_overlap": col("pred_overlap_hz"),
        "C_sector": col("pred_sector_hz"),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred-dir", required=True, help="Directory with *_pred.csv files")
    ap.add_argument("--out-dir", default="figures/dips_overlay", help="Output directory for PNGs")
    args = ap.parse_args()

    pred_dir = Path(args.pred_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(pred_dir.glob("*_pred.csv"))
    if not files:
        raise SystemExit(f"No *_pred.csv files found in {pred_dir}")

    for p in files:
        d = _read_pred_csv(p)
        tau = d["tau_ps"]
        Cobs = d["C_obs"]
        Cover = d["C_overlap"]
        Csec = d["C_sector"]

        curve = p.stem.replace("_pred", "")
        fig_path = out_dir / f"{curve}_overlay.png"

        plt.figure()
        plt.plot(tau, Cobs, marker="o", linestyle="None", label="data")
        plt.plot(tau, Cover, linestyle="-", label="standard overlap")
        plt.plot(tau, Csec, linestyle="-", label="sector survival")
        plt.xlabel("Centered delay τ (ps)")
        plt.ylabel("Coincidence rate (Hz)")
        plt.title(f"{curve}: data vs model predictions")
        plt.legend()
        plt.tight_layout()
        plt.savefig(fig_path, dpi=200)
        plt.close()

        print(f"[OK] wrote {fig_path}")


if __name__ == "__main__":
    main()