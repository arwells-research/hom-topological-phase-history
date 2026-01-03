#!/usr/bin/env python3
"""
Phase-1′-B deterministic region metrics (no refits).

Reads:
  outputs/phase1/predictions/FIG_3B_pred.csv

Computes, for each model (overlap, sector):
  - RMSE_center, RMSE_envelope
  - MeanResidual_center
  - MaxAbsResidual_center

Center window is locked: |tau| <= 0.25 ps
"""

from __future__ import annotations

import math
import pandas as pd


PRED_CSV = "outputs/phase1/predictions/FIG_3B_pred.csv"
CENTER_ABS_TAU_PS = 0.25

TAU_CANDIDATES = ["tau_ps", "tau", "delay_ps", "delay", "tau_centered_ps"]
DATA_Y_CANDIDATES = ["coincidence_hz", "coincidence", "y_hz", "counts_hz", "rate_hz", "data_hz", "obs_hz"]
PRED_OVERLAP_CANDIDATES = [
    "overlap_pred_hz",
    "pred_overlap_hz",
    "standard_overlap_hz",
    "standard_overlap_pred_hz",
    "overlap_hz",
]
PRED_SECTOR_CANDIDATES = [
    "sector_pred_hz",
    "pred_sector_hz",
    "sector_survival_hz",
    "sector_survival_pred_hz",
    "sector_hz",
]


def pick_col(df: pd.DataFrame, candidates: list[str]) -> str:
    cols = list(df.columns)
    for c in candidates:
        if c in cols:
            return c
    lower_map = {c.lower(): c for c in cols}
    for c in candidates:
        if c.lower() in lower_map:
            return lower_map[c.lower()]
    raise KeyError(f"None of {candidates} found. Columns present: {cols}")


def rmse(err: pd.Series) -> float:
    return float(math.sqrt(float((err * err).mean())))


def main() -> None:
    df = pd.read_csv(PRED_CSV)

    tau_col = pick_col(df, TAU_CANDIDATES)
    y_col = pick_col(df, DATA_Y_CANDIDATES)
    o_col = pick_col(df, PRED_OVERLAP_CANDIDATES)
    s_col = pick_col(df, PRED_SECTOR_CANDIDATES)

    # Enforce numeric
    for c in [tau_col, y_col, o_col, s_col]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df = df.dropna(subset=[tau_col, y_col, o_col, s_col]).copy()
    if df.empty:
        raise SystemExit("No valid numeric rows after coercion/dropna.")

    center = df[df[tau_col].abs() <= CENTER_ABS_TAU_PS]
    env = df[df[tau_col].abs() > CENTER_ABS_TAU_PS]

    def metrics(pred_col: str):
        resid = df[pred_col] - df[y_col]
        resid_center = center[pred_col] - center[y_col]
        resid_env = env[pred_col] - env[y_col]

        out = {
            "RMSE_center": rmse(resid_center) if len(resid_center) else float("nan"),
            "RMSE_envelope": rmse(resid_env) if len(resid_env) else float("nan"),
            "MeanResidual_center": float(resid_center.mean()) if len(resid_center) else float("nan"),
            "MaxAbsResidual_center": float(resid_center.abs().max()) if len(resid_center) else float("nan"),
            "n_center": int(len(resid_center)),
            "n_envelope": int(len(resid_env)),
        }
        return out

    m_overlap = metrics(o_col)
    m_sector = metrics(s_col)

    print("Phase-1′-B region metrics (FIG_3B)")
    print(f"CSV: {PRED_CSV}")
    print(f"tau column: {tau_col}  |  data column: {y_col}")
    print(f"center window: |tau| <= {CENTER_ABS_TAU_PS} ps")
    print("")
    print(f"Overlap pred col: {o_col}")
    for k, v in m_overlap.items():
        print(f"  {k}: {v:.6g}" if isinstance(v, float) else f"  {k}: {v}")
    print("")
    print(f"Sector pred col:  {s_col}")
    for k, v in m_sector.items():
        print(f"  {k}: {v:.6g}" if isinstance(v, float) else f"  {k}: {v}")


if __name__ == "__main__":
    main()