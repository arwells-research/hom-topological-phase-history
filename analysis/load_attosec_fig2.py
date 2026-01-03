#!/usr/bin/env python3
"""
Loader for the Attosecond-resolution HOM dataset (FIG 2a–2c).

Files are numeric matrices with either:
  - shape (k, N) where k is number of series, or
  - shape (N, k)

We extract:
  - tau_ps: stage delay in ps (tau series)
  - coincidence_hz: experimental coincidence counts in s^-1 (treated as Hz)

This module is intentionally "dumb I/O": no fitting, no smoothing, no centering.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Fig2LoadResult:
    stem: str
    df: pd.DataFrame
    series_shape: Tuple[int, int]
    tau_series_index: int
    y_series_index: int


def _load_matrix(path: Path) -> np.ndarray:
    if not path.exists():
        raise FileNotFoundError(str(path))
    try:
        return np.loadtxt(path, delimiter=",")
    except Exception:
        return np.loadtxt(path)


def _as_series_by_sample(M: np.ndarray) -> np.ndarray:
    """
    Return array shaped (k, N) meaning k series, N samples.
    """
    if M.ndim != 2:
        raise ValueError(f"Expected 2D array, got shape {M.shape}")

    # Prefer orientation with small k (<=10) as "series"
    if M.shape[0] <= 10 and M.shape[1] > M.shape[0]:
        return M
    if M.shape[1] <= 10 and M.shape[0] > M.shape[1]:
        return M.T

    # Ambiguous; choose smaller dimension as k
    return M if M.shape[0] <= M.shape[1] else M.T


def _is_tau_like(v: np.ndarray) -> bool:
    v = v[np.isfinite(v)]
    if v.size < 10:
        return False
    vmin, vmax = float(v.min()), float(v.max())
    spans_zero = (vmin < 0.0) and (vmax > 0.0)
    span = vmax - vmin
    # Very loose bounds: reject obviously non-delay values (huge spans)
    scale_ok = (span > 1e-6) and (span < 1e3)
    return spans_zero and scale_ok


def _pick_tau_index(S: np.ndarray) -> int:
    k, _ = S.shape
    for i in range(k):
        if _is_tau_like(S[i, :]):
            return i
    # Fallback: choose series with largest signed span
    spans = [(i, float(np.nanmax(S[i, :]) - np.nanmin(S[i, :]))) for i in range(k)]
    return max(spans, key=lambda t: t[1])[0]


def _pick_y_index(S: np.ndarray, tau_idx: int) -> int:
    """
    Heuristic for coincidence series:
    - choose among non-tau series the one with largest median magnitude.
    """
    k, _ = S.shape
    cand = [i for i in range(k) if i != tau_idx]
    med_mags = []
    for i in cand:
        v = S[i, :]
        v = v[np.isfinite(v)]
        med = float(np.median(np.abs(v))) if v.size else float("nan")
        med_mags.append((i, med))
    return max(med_mags, key=lambda t: t[1])[0]


def load_fig2(stem: str, root: Path) -> Fig2LoadResult:
    """
    Load fig2a/fig2b/fig2c from `root` directory (no extension).

    Returns DataFrame with columns:
      - tau_ps
      - coincidence_hz
    """
    path = root / stem
    M = _load_matrix(path)
    S = _as_series_by_sample(M)
    tau_idx = _pick_tau_index(S)
    y_idx = _pick_y_index(S, tau_idx)

    tau = pd.to_numeric(pd.Series(S[tau_idx, :]), errors="coerce")
    y = pd.to_numeric(pd.Series(S[y_idx, :]), errors="coerce")

    df = pd.DataFrame({"tau_ps": tau, "coincidence_hz": y}).dropna()
    df = df.sort_values("tau_ps").reset_index(drop=True)

    return Fig2LoadResult(
        stem=stem,
        df=df,
        series_shape=tuple(S.shape),
        tau_series_index=tau_idx,
        y_series_index=y_idx,
    )