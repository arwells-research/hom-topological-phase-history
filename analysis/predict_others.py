"""
analysis/predict_others.py

Phase-1′: Predict all non-anchor configurations using anchor-fitted parameters.

This script:
- loads anchor-fit results from outputs/phase1/fit_anchor_results.json
- loads all curve CSVs in data/raw/ehrhardt2024 (or a configured subset)
- for each curve:
    - estimates baseline from wings (same policy as anchor; symmetric)
    - computes predictions from BOTH models without refitting:
        - standard overlap model (scale fixed from anchor)
        - sector-survival model (D fixed from anchor)
- writes per-curve prediction CSVs to:
    outputs/phase1/predictions/<curve_id>_pred.csv
- writes an index JSON summary to:
    outputs/phase1/predictions/index.json

This script does NOT compute χ² or residual plots; that is handled by
analysis/residuals.py and analysis/stats.py.

Usage:
    python -m analysis.predict_others --data-root data/raw/ehrhardt2024

Expected input CSV schema (per curve):
    tau_ps, coincidence_hz, (optional) coincidence_err_hz
"""

from __future__ import annotations

import argparse
import warnings
import csv
import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

from models.standard_overlap import OverlapParams, predict as predict_overlap
from models.sector_survival import SectorParams, predict as predict_sector


# ----------------------------
# I/O helpers
# ----------------------------

def _load_curve_csv(path: Path) -> Dict[str, np.ndarray]:
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if not rows:
        raise ValueError(f"Empty CSV: {path}")

    # Normalize likely column names
    def pick(cands):
        for c in cands:
            if c in rows[0]:
                return c
        return None

    col_tau = pick(["tau_ps", "delay_ps", "tau", "delay"])
    col_C = pick(["coincidence_hz", "coincidence", "C_hz", "C"])
    col_Cerr = pick(["coincidence_err_hz", "coincidence_err", "Cerr_hz", "C_err"])

    if col_tau is None or col_C is None:
        # Not a HOM dip curve (e.g., z-scan or visibility vs z).
        raise KeyError(
            f"NOT_A_DIP_CURVE columns={list(rows[0].keys())} file={path}"
        )

    tau = np.array([float(r[col_tau]) for r in rows], dtype=float)
    C = np.array([float(r[col_C]) for r in rows], dtype=float)
    Cerr = None
    if col_Cerr is not None:
        Cerr = np.array([float(r[col_Cerr]) for r in rows], dtype=float)

    # Sort by tau
    idx = np.argsort(tau)
    tau, C = tau[idx], C[idx]
    if Cerr is not None:
        Cerr = Cerr[idx]

    return {"tau_ps": tau, "C": C, "Cerr": Cerr}


def _estimate_baseline_from_wings(tau_ps: np.ndarray, C: np.ndarray) -> float:
    tau_ps = np.asarray(tau_ps, dtype=float)
    C = np.asarray(C, dtype=float)
    m = np.max(np.abs(tau_ps))
    if m <= 0:
        return float(np.mean(C))
    wing = np.abs(tau_ps) > 0.8 * m
    if np.sum(wing) < 3:
        order = np.argsort(np.abs(tau_ps))
        k = max(3, int(0.1 * len(order)))
        return float(np.mean(C[order[-k:]]))
    return float(np.mean(C[wing]))


def _write_pred_csv(
    out_path: Path,
    tau_ps: np.ndarray,
    C_obs: np.ndarray,
    Cerr: Optional[np.ndarray],
    C_pred_overlap: np.ndarray,
    C_pred_sector: np.ndarray,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = ["tau_ps", "coincidence_hz", "pred_overlap_hz", "pred_sector_hz"]
    if Cerr is not None:
        fieldnames.insert(2, "coincidence_err_hz")

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for i in range(len(tau_ps)):
            row = {
                "tau_ps": float(tau_ps[i]),
                "coincidence_hz": float(C_obs[i]),
                "pred_overlap_hz": float(C_pred_overlap[i]),
                "pred_sector_hz": float(C_pred_sector[i]),
            }
            if Cerr is not None:
                row["coincidence_err_hz"] = float(Cerr[i])
            w.writerow(row)


# ----------------------------
# Main
# ----------------------------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", required=True, help="Path to data/raw/ehrhardt2024")
    ap.add_argument(
        "--fit-json",
        default="outputs/phase1/fit_anchor_results.json",
        help="Anchor fit results JSON path",
    )
    ap.add_argument(
        "--output-dir",
        default="outputs/phase1/predictions",
        help="Output directory for per-curve prediction CSVs",
    )
    ap.add_argument(
        "--include",
        default=None,
        help=(
            "Optional comma-separated list of curve CSV basenames to include "
            "(e.g., FIG_3B.csv,FIG_3E.csv). Default: include all *.csv in data-root."
        ),
    )
    args = ap.parse_args()

    data_root = Path(args.data_root)
    fit_json = Path(args.fit_json)
    out_dir = Path(args.output_dir)

    if not fit_json.exists():
        raise FileNotFoundError(f"Fit JSON not found: {fit_json}")

    fit = json.loads(fit_json.read_text(encoding="utf-8"))

    anchor_info = fit["anchor"]
    sigma_mode_ps = float(anchor_info["sigma_mode_ps"])
    sigma_jitter_ps = float(anchor_info.get("sigma_jitter_ps", 0.0))

    # Load fitted params (anchor only)
    op = fit["fit"]["standard_overlap"]
    sp = fit["fit"]["sector_survival"]
    overlap_params = OverlapParams(scale=float(op["scale"]))
    sector_params = SectorParams(D=float(sp["D"]))

    # Determine which curve files to include
    if args.include:
        include = [s.strip() for s in args.include.split(",") if s.strip()]
        curve_files = [data_root / s for s in include]
    else:
        curve_files = sorted(data_root.glob("*.csv"))

    if not curve_files:
        raise FileNotFoundError(f"No CSV files found under: {data_root}")

    # Anchor filename (for reporting only)
    anchor_file = Path(fit["dataset"]["anchor_file"]).name

    index: Dict[str, Dict[str, object]] = {
        "lock": fit.get("lock", {}),
        "input": {
            "data_root": str(data_root),
            "fit_json": str(fit_json),
            "anchor_file": anchor_file,
        },
        "shared_fixed": {
            "sigma_mode_ps": sigma_mode_ps,
            "sigma_jitter_ps": sigma_jitter_ps,
            "standard_overlap_params": asdict(overlap_params),
            "sector_survival_params": asdict(sector_params),
        },
        "curves": {},
    }

    out_dir.mkdir(parents=True, exist_ok=True)

    for path in curve_files:
        try:
            d = _load_curve_csv(path)
        except KeyError as e:
            warnings.warn(str(e))
            continue
        tau_ps = d["tau_ps"]
        C_obs = d["C"]

        # Center delay at dip minimum (same rule as anchor)
        i_min = int(np.argmin(C_obs))
        tau0 = tau_ps[i_min]
        tau_ps = tau_ps - tau0        
        Cerr = d["Cerr"]

        baseline = _estimate_baseline_from_wings(tau_ps, C_obs)

        # Predictions (no refitting; only baseline differs per configuration)
        C_pred_overlap = predict_overlap(
            tau_ps,
            overlap_params,
            sigma_ps=sigma_mode_ps,
            baseline=baseline,
        )

        C_pred_sector = predict_sector(
            tau_ps,
            sector_params,
            sigma_mode_ps=sigma_mode_ps,
            sigma_jitter_ps=sigma_jitter_ps,
            baseline=baseline,
            amplitude=1.0,           # Phase-1′ locked policy
            barrier=np.pi,           # Phase-1′ locked
            n_terms=3,               # Phase-1′ locked
        )

        curve_id = path.stem
        out_csv = out_dir / f"{curve_id}_pred.csv"
        _write_pred_csv(out_csv, tau_ps, C_obs, Cerr, C_pred_overlap, C_pred_sector)

        index["curves"][curve_id] = {
            "input_file": str(path),
            "output_pred_csv": str(out_csv),
            "baseline_hz": float(baseline),
            "n_points": int(len(tau_ps)),
            "has_errors": bool(Cerr is not None),
        }

        print(f"[OK] {curve_id}: wrote {out_csv.name}")

    index_path = out_dir / "index.json"
    index_path.write_text(json.dumps(index, indent=2, sort_keys=True), encoding="utf-8")
    print(f"\nWrote index: {index_path}")


if __name__ == "__main__":
    main()