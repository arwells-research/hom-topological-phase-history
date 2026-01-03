"""
analysis/fit_anchor.py

Phase-1′: Fit the single free parameter on the anchor curve only.

This script:
- loads the locked dataset (FIG_3B),
- estimates per-curve baseline from wings (conservative, symmetric),
- fits exactly ONE parameter for each model:
    - standard overlap model: scale
    - sector-survival model: D
- writes fitted parameters and the derived baseline to:
    outputs/phase1/fit_anchor_results.json

No predictions for other configurations occur here.
No refitting is permitted outside this script.

Usage:
    python -m analysis.fit_anchor --data-root data/raw/ehrhardt2024

Expected input CSV schema (per curve):
    tau_ps, coincidence_hz, (optional) coincidence_err_hz

If your raw files use different column names, create a deterministic
adapter in data/processed/ and keep raw read-only.
"""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict
from pathlib import Path
from typing import Dict, Tuple

import numpy as np

from models.standard_overlap import fit_anchor as fit_anchor_overlap
from models.sector_survival import fit_anchor as fit_anchor_sector


# ----------------------------
# I/O helpers
# ----------------------------

def _load_curve_csv(path: Path) -> Dict[str, np.ndarray]:
    """
    Load a curve CSV with minimal assumptions.

    Required:
      - tau_ps
      - coincidence_hz  (or coincidence)

    Optional:
      - coincidence_err_hz

    Returns dict with keys:
      - tau_ps
      - C
      - Cerr (may be None)
    """
    import csv

    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        raise ValueError(f"Empty CSV: {path}")

    # Normalize possible column names
    def pick_col(candidates):
        for c in candidates:
            if c in rows[0]:
                return c
        return None

    col_tau = pick_col(["tau_ps", "delay_ps", "tau", "delay"])
    col_C = pick_col(["coincidence_hz", "coincidence", "C_hz", "C"])
    col_Cerr = pick_col(["coincidence_err_hz", "coincidence_err", "Cerr_hz", "C_err"])

    if col_tau is None or col_C is None:
        raise ValueError(
            f"CSV missing required columns. Found columns={list(rows[0].keys())}. "
            f"Need tau_ps and coincidence_hz (or synonyms). File={path}"
        )

    tau = np.array([float(r[col_tau]) for r in rows], dtype=float)
    C = np.array([float(r[col_C]) for r in rows], dtype=float)
    Cerr = None
    if col_Cerr is not None:
        Cerr = np.array([float(r[col_Cerr]) for r in rows], dtype=float)

    # Sort by tau for cleanliness
    idx = np.argsort(tau)
    tau, C = tau[idx], C[idx]
    if Cerr is not None:
        Cerr = Cerr[idx]

    return {"tau_ps": tau, "C": C, "Cerr": Cerr}


def _estimate_baseline_from_wings(tau_ps: np.ndarray, C: np.ndarray) -> float:
    """
    Conservative baseline: mean of outer 20% of |tau| range.
    Same policy used by both models for fairness.

    baseline := mean(C(|tau| > 0.8*max|tau|))
    """
    tau_ps = np.asarray(tau_ps, dtype=float)
    C = np.asarray(C, dtype=float)
    m = np.max(np.abs(tau_ps))
    if m <= 0:
        return float(np.mean(C))
    wing = np.abs(tau_ps) > 0.8 * m
    if np.sum(wing) < 3:
        # Fallback: outer 10% by rank on |tau|
        order = np.argsort(np.abs(tau_ps))
        k = max(3, int(0.1 * len(order)))
        wing_idx = order[-k:]
        return float(np.mean(C[wing_idx]))
    return float(np.mean(C[wing]))


# ----------------------------
# Phase-1′ fixed choices
# ----------------------------

LOCK = {
    "phase": "Phase-1′",
    "anchor_curve_id": "FIG_3B",
    # Barrier fixed by geometry
    "sector_barrier": float(np.pi),
    # Survival series truncation (symmetric, fixed before seeing results)
    "sector_series_terms_each_side": 3,
    # Amplitude policy: fixed to 1.0 (no extra free params)
    "sector_amplitude_policy": "fixed_one",
    # Baseline estimation policy
    "baseline_policy": "outer_20pct_wings_mean",
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", required=True, help="Path to data/raw/ehrhardt2024")
    ap.add_argument("--anchor", default="FIG_3B.csv", help="Anchor CSV filename (default FIG_3B.csv)")
    ap.add_argument(
        "--sigma-mode-ps",
        type=float,
        default=None,
        help=(
            "Fixed mode temporal width (ps). If omitted, a conservative proxy will be "
            "computed from the anchor dip width (placeholder). In Phase-1′ you should "
            "prefer extracting/deriving this from dataset documentation."
        ),
    )
    ap.add_argument(
        "--sigma-jitter-ps",
        type=float,
        default=0.0,
        help="Detector jitter (ps). Default 0.0 unless documented.",
    )
    ap.add_argument(
        "--output",
        default="outputs/phase1/fit_anchor_results.json",
        help="Output JSON path",
    )
    args = ap.parse_args()

    data_root = Path(args.data_root)
    anchor_path = data_root / args.anchor
    if not anchor_path.exists():
        raise FileNotFoundError(f"Anchor CSV not found: {anchor_path}")

    # Load anchor curve
    d = _load_curve_csv(anchor_path)
    tau_ps = d["tau_ps"]
    C = d["C"]

    # Center delay so that τ=0 corresponds to dip minimum (coordinate normalization)
    # This is NOT a fit parameter and is applied identically to all models.
    i_min = int(np.argmin(C))
    tau0 = tau_ps[i_min]
    tau_ps = tau_ps - tau0

    baseline = _estimate_baseline_from_wings(tau_ps, C)

    # ----------------------------
    # Choose sigma for overlap baseline
    # ----------------------------
    # Phase-1′ requires sigma_mode_ps to be fixed by documentation/policy.
    # For now, we allow an explicit CLI value (preferred), else a conservative
    # proxy derived from the observed half-width scale (placeholder).
    if args.sigma_mode_ps is None:
        # Placeholder: derive a rough width from where C rises halfway back to baseline.
        # This is NOT the final locked method; treat as temporary until dataset.yaml is filled.
        Cmin = float(np.min(C))
        target = 0.5 * (baseline + Cmin)
        # Find nearest points on each side of tau=0
        i0 = int(np.argmin(np.abs(tau_ps)))
        left = np.where(C[:i0] >= target)[0]
        right = np.where(C[i0:] >= target)[0]
        if len(left) == 0 or len(right) == 0:
            sigma_mode_ps = float(0.25 * (np.max(tau_ps) - np.min(tau_ps)))
        else:
            tL = tau_ps[left[-1]]
            tR = tau_ps[i0 + right[0]]
            fwhm_proxy = float(tR - tL)
            # For Gaussian overlap exp(-tau^2/4sigma^2), FWHM occurs when exp(-tau^2/4sigma^2)=1/2
            # => tau = 2*sigma*sqrt(ln 2) => sigma = FWHM / (2*sqrt(ln 2))
            sigma_mode_ps = fwhm_proxy / (2.0 * np.sqrt(np.log(2.0)))
        sigma_mode_ps_source = "proxy_from_anchor_half_return (TEMPORARY)"
    else:
        sigma_mode_ps = float(args.sigma_mode_ps)
        sigma_mode_ps_source = "cli_fixed"

    sigma_jitter_ps = float(args.sigma_jitter_ps)

    # ----------------------------
    # Fit models on anchor
    # ----------------------------
    overlap_params = fit_anchor_overlap(tau_ps, C, sigma_ps=sigma_mode_ps)
    sector_params = fit_anchor_sector(
        tau_ps,
        C,
        sigma_mode_ps=sigma_mode_ps,
        sigma_jitter_ps=sigma_jitter_ps,
        barrier=LOCK["sector_barrier"],
        n_terms=LOCK["sector_series_terms_each_side"],
        amplitude_policy=LOCK["sector_amplitude_policy"],
    )

    out = {
        "lock": LOCK,
        "dataset": {
            "data_root": str(data_root),
            "anchor_file": str(anchor_path),
        },
        "anchor": {
            "baseline_hz": baseline,
            "sigma_mode_ps": sigma_mode_ps,
            "sigma_mode_source": sigma_mode_ps_source,
            "sigma_jitter_ps": sigma_jitter_ps,
        },
        "fit": {
            "standard_overlap": asdict(overlap_params),
            "sector_survival": asdict(sector_params),
        },
    }

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, sort_keys=True), encoding="utf-8")

    print(f"Wrote: {out_path}")
    print("Fitted parameters (anchor only):")
    print(f"  baseline_hz={baseline:.6g}")
    print(f"  sigma_mode_ps={sigma_mode_ps:.6g} ({sigma_mode_ps_source})")
    print(f"  sigma_jitter_ps={sigma_jitter_ps:.6g}")
    print(f"  standard_overlap.scale={overlap_params.scale:.6g}")
    print(f"  sector_survival.D={sector_params.D:.6g}")


if __name__ == "__main__":
    main()