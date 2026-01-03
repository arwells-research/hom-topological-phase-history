#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import numpy as np

FIG2_DIR = Path("data/raw/attosecond_hom")
FIGS = ["fig2a", "fig2b", "fig2c", "fig2d"]

def load_matrix(stem: str) -> np.ndarray:
    p = FIG2_DIR / stem  # no extension in this dataset
    if not p.exists():
        raise FileNotFoundError(f"Missing {p}")
    # try comma-delimited first, then whitespace
    try:
        return np.loadtxt(p, delimiter=",")
    except Exception:
        return np.loadtxt(p)

def _is_tau_like(v: np.ndarray) -> bool:
    v = v[np.isfinite(v)]
    if v.size < 10:
        return False
    vmin, vmax = float(v.min()), float(v.max())
    # tau should span around 0 and be in ps-ish scale (sub-ps to few ps)
    spans_zero = (vmin < 0.0) and (vmax > 0.0)
    span = vmax - vmin
    # loose bounds: allow up to tens of ps just in case, but reject huge scales
    scale_ok = (span > 1e-3) and (span < 1e3)
    return spans_zero and scale_ok

def pick_tau_and_y(M: np.ndarray):
    if M.ndim != 2:
        raise ValueError(f"Expected 2D array, got {M.shape}")

    # Normalize to "series x samples" as S (k, N)
    if M.shape[0] <= 10 and M.shape[1] > M.shape[0]:
        S = M
    elif M.shape[1] <= 10 and M.shape[0] > M.shape[1]:
        S = M.T
    else:
        # ambiguous; choose the orientation with fewer series
        S = M if M.shape[0] <= M.shape[1] else M.T

    k, n = S.shape
    if k < 2:
        raise ValueError(f"Too few series: shape {S.shape}")

    # 1) identify tau-like series
    tau_idx = None
    for i in range(k):
        if _is_tau_like(S[i, :]):
            tau_idx = i
            break
    if tau_idx is None:
        # fallback: choose series with largest signed span
        spans = [(i, float(np.nanmax(S[i, :]) - np.nanmin(S[i, :]))) for i in range(k)]
        tau_idx = max(spans, key=lambda t: t[1])[0]

    tau = S[tau_idx, :]

    # 2) choose coincidence series among remaining indices.
    # Heuristic: coincidence counts (s^-1) tends to have the largest median magnitude.
    cand = [i for i in range(k) if i != tau_idx]
    med_mags = []
    for i in cand:
        v = S[i, :]
        v = v[np.isfinite(v)]
        med = float(np.median(np.abs(v))) if v.size else float("nan")
        med_mags.append((i, med))
    # pick the largest-magnitude series
    y_idx = max(med_mags, key=lambda t: t[1])[0]
    y = S[y_idx, :]

    return tau, y, tau_idx, y_idx, S.shape

def main():
    rows = []
    for stem in FIGS:
        M = load_matrix(stem)
        tau, y, tau_idx, y_idx, shp = pick_tau_and_y(M)

        mask = np.isfinite(tau) & np.isfinite(y)
        tau = tau[mask]
        y = y[mask]
        if tau.size == 0:
            raise SystemExit(f"{stem}: no valid samples after filtering")

        i = int(np.argmin(y))
        ymin = float(y[i])
        tau_min = float(tau[i])
        n = int(len(y))

        rows.append((stem, ymin, tau_min, n, shp, tau_idx, y_idx))

    rows_sorted = sorted(rows, key=lambda r: r[1])

    print("FIG2 minima (anchor rule = deepest dip):")
    for stem, ymin, tau_min, n, shp, tau_idx, y_idx in rows_sorted:
        print(f"  {stem}: min_y={ymin:.6g} at tau={tau_min:.6g} ps (n={n}) "
              f"| series_shape={shp} | tau_series={tau_idx} | y_series={y_idx}")

    print(f"\nANCHOR = {rows_sorted[0][0]}")

if __name__ == "__main__":
    main()