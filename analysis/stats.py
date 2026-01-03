"""
analysis/stats.py

Phase-1′: Compute summary statistics and χ² comparisons for both models.

Inputs:
- outputs/phase1/residuals/<curve>_residuals.csv
- outputs/phase1/residuals/index.json

Outputs:
- outputs/phase1/stats/curve_stats.csv
- outputs/phase1/stats/curve_stats.json
- outputs/phase1/stats/summary.json

Metrics computed per curve:
- SSE (sum of squared errors) for overlap and sector models
- RMSE for overlap and sector models
- If measurement errors are present:
    - χ² and reduced χ² for each model
    - Δχ² = χ²_overlap - χ²_sector

Also computed overall (across curves):
- total SSE, total RMSE (pooled)
- total χ² and Δχ² (if errors available for at least one curve)

Usage:
    python -m analysis.stats --resid-dir outputs/phase1/residuals
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np


@dataclass
class CurveStats:
    curve_id: str
    n: int
    has_errors: bool

    sse_overlap: float
    sse_sector: float
    rmse_overlap: float
    rmse_sector: float

    chi2_overlap: Optional[float] = None
    chi2_sector: Optional[float] = None
    redchi2_overlap: Optional[float] = None
    redchi2_sector: Optional[float] = None
    delta_chi2: Optional[float] = None  # overlap - sector


def _load_residuals_csv(path: Path) -> Dict[str, np.ndarray]:
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if not rows:
        raise ValueError(f"Empty CSV: {path}")

    tau = np.array([float(r["tau_ps"]) for r in rows], dtype=float)
    r_o = np.array([float(r["resid_overlap_hz"]) for r in rows], dtype=float)
    r_s = np.array([float(r["resid_sector_hz"]) for r in rows], dtype=float)

    Cerr = None
    if "coincidence_err_hz" in rows[0]:
        Cerr = np.array([float(r["coincidence_err_hz"]) for r in rows], dtype=float)

    return {"tau_ps": tau, "r_overlap": r_o, "r_sector": r_s, "Cerr": Cerr}


def _compute_stats(curve_id: str, r_o: np.ndarray, r_s: np.ndarray, Cerr: Optional[np.ndarray]) -> CurveStats:
    r_o = np.asarray(r_o, dtype=float)
    r_s = np.asarray(r_s, dtype=float)

    sse_o = float(np.sum(r_o ** 2))
    sse_s = float(np.sum(r_s ** 2))
    n = int(len(r_o))

    rmse_o = float(np.sqrt(sse_o / n)) if n > 0 else float("nan")
    rmse_s = float(np.sqrt(sse_s / n)) if n > 0 else float("nan")

    has_errors = Cerr is not None
    if not has_errors:
        return CurveStats(
            curve_id=curve_id,
            n=n,
            has_errors=False,
            sse_overlap=sse_o,
            sse_sector=sse_s,
            rmse_overlap=rmse_o,
            rmse_sector=rmse_s,
        )

    Cerr = np.asarray(Cerr, dtype=float)
    Cerr_safe = np.where(Cerr == 0.0, np.nan, Cerr)

    z_o = r_o / Cerr_safe
    z_s = r_s / Cerr_safe

    # χ² = sum(z^2) ignoring NaNs
    chi2_o = float(np.nansum(z_o ** 2))
    chi2_s = float(np.nansum(z_s ** 2))

    # Degrees of freedom: n - k, with k=1 (single fitted parameter), but:
    # - Only anchor was fitted; here we still report reduced χ² assuming k=0 for non-anchor
    #   OR k=1 for anchor. We do not know which curve is anchor from residuals alone.
    #
    # Policy:
    # - report reduced χ² using dof = n - 0 (i.e., descriptive), and separately provide raw χ².
    # The analysis report can note that only the anchor consumes one dof.
    dof = max(1, n)  # avoid divide-by-zero
    red_o = float(chi2_o / dof)
    red_s = float(chi2_s / dof)

    return CurveStats(
        curve_id=curve_id,
        n=n,
        has_errors=True,
        sse_overlap=sse_o,
        sse_sector=sse_s,
        rmse_overlap=rmse_o,
        rmse_sector=rmse_s,
        chi2_overlap=chi2_o,
        chi2_sector=chi2_s,
        redchi2_overlap=red_o,
        redchi2_sector=red_s,
        delta_chi2=float(chi2_o - chi2_s),
    )


def _write_curve_stats_csv(out_path: Path, stats: Dict[str, CurveStats]) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "curve_id",
        "n",
        "has_errors",
        "sse_overlap",
        "sse_sector",
        "rmse_overlap",
        "rmse_sector",
        "chi2_overlap",
        "chi2_sector",
        "redchi2_overlap",
        "redchi2_sector",
        "delta_chi2",
    ]

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for curve_id in sorted(stats.keys()):
            s = stats[curve_id]
            row = {
                "curve_id": s.curve_id,
                "n": s.n,
                "has_errors": int(s.has_errors),
                "sse_overlap": s.sse_overlap,
                "sse_sector": s.sse_sector,
                "rmse_overlap": s.rmse_overlap,
                "rmse_sector": s.rmse_sector,
                "chi2_overlap": s.chi2_overlap if s.chi2_overlap is not None else "",
                "chi2_sector": s.chi2_sector if s.chi2_sector is not None else "",
                "redchi2_overlap": s.redchi2_overlap if s.redchi2_overlap is not None else "",
                "redchi2_sector": s.redchi2_sector if s.redchi2_sector is not None else "",
                "delta_chi2": s.delta_chi2 if s.delta_chi2 is not None else "",
            }
            w.writerow(row)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--resid-dir",
        default="outputs/phase1/residuals",
        help="Directory containing *_residuals.csv and index.json",
    )
    ap.add_argument(
        "--out-dir",
        default="outputs/phase1/stats",
        help="Directory to write stats outputs",
    )
    args = ap.parse_args()

    resid_dir = Path(args.resid_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    index_path = resid_dir / "index.json"
    if not index_path.exists():
        raise FileNotFoundError(f"Missing residuals index.json: {index_path}")

    resid_index = json.loads(index_path.read_text(encoding="utf-8"))
    curves = resid_index.get("curves", {})
    if not curves:
        raise ValueError("Residuals index.json contains no curves entries.")

    curve_stats: Dict[str, CurveStats] = {}

    # Totals
    total_sse_o = 0.0
    total_sse_s = 0.0
    total_n = 0

    total_chi2_o = 0.0
    total_chi2_s = 0.0
    total_n_chi = 0
    any_errors = False

    for curve_id, meta in curves.items():
        resid_csv = Path(meta["residuals_csv"])
        if not resid_csv.exists():
            resid_csv = resid_dir / Path(meta["residuals_csv"]).name
        if not resid_csv.exists():
            raise FileNotFoundError(f"Residuals CSV not found for {curve_id}: {meta['residuals_csv']}")

        d = _load_residuals_csv(resid_csv)
        s = _compute_stats(curve_id, d["r_overlap"], d["r_sector"], d["Cerr"])
        curve_stats[curve_id] = s

        total_sse_o += s.sse_overlap
        total_sse_s += s.sse_sector
        total_n += s.n

        if s.has_errors and s.chi2_overlap is not None and s.chi2_sector is not None:
            any_errors = True
            total_chi2_o += float(s.chi2_overlap)
            total_chi2_s += float(s.chi2_sector)
            total_n_chi += s.n

        print(f"[OK] {curve_id}: RMSE overlap={s.rmse_overlap:.6g}, sector={s.rmse_sector:.6g}")

    # Pooled RMSE
    pooled_rmse_o = float(np.sqrt(total_sse_o / total_n)) if total_n > 0 else float("nan")
    pooled_rmse_s = float(np.sqrt(total_sse_s / total_n)) if total_n > 0 else float("nan")

    summary = {
        "n_total": total_n,
        "pooled": {
            "sse_overlap": total_sse_o,
            "sse_sector": total_sse_s,
            "rmse_overlap": pooled_rmse_o,
            "rmse_sector": pooled_rmse_s,
            "delta_sse": float(total_sse_o - total_sse_s),
        },
        "chi2": None,
        "notes": {
            "reduced_chi2_policy": "descriptive dof=n per curve; only anchor consumes 1 fitted parameter",
            "anchor_fit_consumes_dof": True,
        },
    }

    if any_errors and total_n_chi > 0:
        summary["chi2"] = {
            "chi2_overlap": total_chi2_o,
            "chi2_sector": total_chi2_s,
            "delta_chi2": float(total_chi2_o - total_chi2_s),
            "n_total_with_errors": total_n_chi,
        }

    # Write outputs
    csv_path = out_dir / "curve_stats.csv"
    _write_curve_stats_csv(csv_path, curve_stats)

    json_path = out_dir / "curve_stats.json"
    json_path.write_text(
        json.dumps({cid: asdict(s) for cid, s in curve_stats.items()}, indent=2, sort_keys=True),
        encoding="utf-8",
    )

    summary_path = out_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")

    print(f"\nWrote: {csv_path}")
    print(f"Wrote: {json_path}")
    print(f"Wrote: {summary_path}")


if __name__ == "__main__":
    main()