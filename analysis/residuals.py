"""
analysis/residuals.py

Phase-1′: Compute residuals for both models across all configurations.

Inputs:
- outputs/phase1/predictions/<curve>_pred.csv files produced by predict_others.py

Outputs:
- outputs/phase1/residuals/<curve>_residuals.csv
- outputs/phase1/residuals/index.json

Residual definitions:
- r_overlap = C_obs - C_pred_overlap
- r_sector  = C_obs - C_pred_sector
- If errors are available (coincidence_err_hz), also compute normalized residuals:
    z_overlap = r_overlap / Cerr
    z_sector  = r_sector  / Cerr

This module does not compute summary statistics or plots; those are in stats.py and
figure scripts (if/when added).

Usage:
    python -m analysis.residuals --pred-dir outputs/phase1/predictions
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Dict, Optional

import numpy as np


def _load_pred_csv(path: Path) -> Dict[str, np.ndarray]:
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if not rows:
        raise ValueError(f"Empty CSV: {path}")

    def has(col: str) -> bool:
        return col in rows[0]

    tau = np.array([float(r["tau_ps"]) for r in rows], dtype=float)
    C = np.array([float(r["coincidence_hz"]) for r in rows], dtype=float)
    pred_o = np.array([float(r["pred_overlap_hz"]) for r in rows], dtype=float)
    pred_s = np.array([float(r["pred_sector_hz"]) for r in rows], dtype=float)

    Cerr = None
    if has("coincidence_err_hz"):
        Cerr = np.array([float(r["coincidence_err_hz"]) for r in rows], dtype=float)

    return {"tau_ps": tau, "C": C, "Cerr": Cerr, "pred_overlap": pred_o, "pred_sector": pred_s}


def _write_residuals_csv(
    out_path: Path,
    tau_ps: np.ndarray,
    C: np.ndarray,
    Cerr: Optional[np.ndarray],
    pred_overlap: np.ndarray,
    pred_sector: np.ndarray,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    r_o = C - pred_overlap
    r_s = C - pred_sector

    fieldnames = [
        "tau_ps",
        "coincidence_hz",
        "pred_overlap_hz",
        "pred_sector_hz",
        "resid_overlap_hz",
        "resid_sector_hz",
    ]

    z_o = z_s = None
    if Cerr is not None:
        # Avoid divide-by-zero; if any zeros exist, mark z as NaN there.
        Cerr_safe = np.where(Cerr == 0.0, np.nan, Cerr)
        z_o = r_o / Cerr_safe
        z_s = r_s / Cerr_safe
        fieldnames.insert(2, "coincidence_err_hz")
        fieldnames += ["z_overlap", "z_sector"]

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for i in range(len(tau_ps)):
            row = {
                "tau_ps": float(tau_ps[i]),
                "coincidence_hz": float(C[i]),
                "pred_overlap_hz": float(pred_overlap[i]),
                "pred_sector_hz": float(pred_sector[i]),
                "resid_overlap_hz": float(r_o[i]),
                "resid_sector_hz": float(r_s[i]),
            }
            if Cerr is not None:
                row["coincidence_err_hz"] = float(Cerr[i])
                row["z_overlap"] = float(z_o[i]) if np.isfinite(z_o[i]) else float("nan")
                row["z_sector"] = float(z_s[i]) if np.isfinite(z_s[i]) else float("nan")
            w.writerow(row)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--pred-dir",
        default="outputs/phase1/predictions",
        help="Directory containing *_pred.csv and index.json",
    )
    ap.add_argument(
        "--out-dir",
        default="outputs/phase1/residuals",
        help="Directory to write *_residuals.csv and index.json",
    )
    args = ap.parse_args()

    pred_dir = Path(args.pred_dir)
    out_dir = Path(args.out_dir)

    index_path = pred_dir / "index.json"
    if not index_path.exists():
        raise FileNotFoundError(f"Missing predictions index.json: {index_path}")

    pred_index = json.loads(index_path.read_text(encoding="utf-8"))
    curves = pred_index.get("curves", {})
    if not curves:
        raise ValueError("Predictions index.json contains no curves entries.")

    out_dir.mkdir(parents=True, exist_ok=True)

    out_index = {
        "input_pred_dir": str(pred_dir),
        "input_index": str(index_path),
        "shared_fixed": pred_index.get("shared_fixed", {}),
        "lock": pred_index.get("lock", {}),
        "curves": {},
    }

    for curve_id, meta in curves.items():
        pred_csv = Path(meta["output_pred_csv"])
        if not pred_csv.exists():
            # Fallback: resolve relative to pred_dir if needed
            pred_csv = pred_dir / Path(meta["output_pred_csv"]).name
        if not pred_csv.exists():
            raise FileNotFoundError(f"Prediction CSV not found for {curve_id}: {meta['output_pred_csv']}")

        d = _load_pred_csv(pred_csv)
        tau_ps = d["tau_ps"]
        C = d["C"]
        Cerr = d["Cerr"]
        pred_overlap = d["pred_overlap"]
        pred_sector = d["pred_sector"]

        out_csv = out_dir / f"{curve_id}_residuals.csv"
        _write_residuals_csv(out_csv, tau_ps, C, Cerr, pred_overlap, pred_sector)

        out_index["curves"][curve_id] = {
            "pred_csv": str(pred_csv),
            "residuals_csv": str(out_csv),
            "n_points": int(len(tau_ps)),
            "has_errors": bool(Cerr is not None),
            "baseline_hz": meta.get("baseline_hz"),
        }

        print(f"[OK] {curve_id}: wrote {out_csv.name}")

    out_index_path = out_dir / "index.json"
    out_index_path.write_text(json.dumps(out_index, indent=2, sort_keys=True), encoding="utf-8")
    print(f"\nWrote index: {out_index_path}")


if __name__ == "__main__":
    main()