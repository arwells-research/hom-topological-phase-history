#!/usr/bin/env python3
"""
Compute region-sliced RMSE (center / shoulder / wing) per curve.

Reads:
  outputs/phase1/predictions/*_pred.csv

Regions are defined in centered delay τ:
  center:   |τ| <= center_ps
  shoulder: center_ps < |τ| <= shoulder_ps
  wing:     |τ| > shoulder_ps

Writes:
  outputs/phase1/stats/region_rmse.csv
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np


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


def _rmse(y: np.ndarray, yhat: np.ndarray, m: np.ndarray) -> float:
    if m.sum() == 0:
        return float("nan")
    e = y[m] - yhat[m]
    return float(np.sqrt(np.mean(e * e)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred-dir", required=True, help="Directory with *_pred.csv files")
    ap.add_argument("--out-csv", default="outputs/phase1/stats/region_rmse.csv", help="Output CSV path")
    ap.add_argument("--center-ps", type=float, default=0.25, help="Center half-width in ps")
    ap.add_argument("--shoulder-ps", type=float, default=0.8, help="Shoulder outer bound in ps")
    args = ap.parse_args()

    pred_dir = Path(args.pred_dir)
    out_csv = Path(args.out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    files = sorted(pred_dir.glob("*_pred.csv"))
    if not files:
        raise SystemExit(f"No *_pred.csv files found in {pred_dir}")

    rows_out = []
    for p in files:
        d = _read_pred_csv(p)
        tau = d["tau_ps"]
        a = np.abs(tau)

        center = a <= args.center_ps
        shoulder = (a > args.center_ps) & (a <= args.shoulder_ps)
        wing = a > args.shoulder_ps

        C = d["C_obs"]
        O = d["C_overlap"]
        S = d["C_sector"]

        curve = p.stem.replace("_pred", "")

        rows_out.append({
            "curve": curve,
            "center_ps": args.center_ps,
            "shoulder_ps": args.shoulder_ps,
            "rmse_overlap_center": _rmse(C, O, center),
            "rmse_sector_center": _rmse(C, S, center),
            "rmse_overlap_shoulder": _rmse(C, O, shoulder),
            "rmse_sector_shoulder": _rmse(C, S, shoulder),
            "rmse_overlap_wing": _rmse(C, O, wing),
            "rmse_sector_wing": _rmse(C, S, wing),
            "n_center": int(center.sum()),
            "n_shoulder": int(shoulder.sum()),
            "n_wing": int(wing.sum()),
        })

    with out_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        w.writeheader()
        w.writerows(rows_out)

    print(f"[OK] wrote {out_csv}")


if __name__ == "__main__":
    main()