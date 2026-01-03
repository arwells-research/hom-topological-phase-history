"""
sector_survival.py

Phase-history sector-survival model for Hong–Ou–Mandel (HOM) interference.

This module implements the Phase-1′ "test model": coincidence suppression is
determined by a survival / admissibility probability for an underlying
phase-history process over an effective interaction window.

Key Phase-1′ constraints enforced by design:
- Exactly one free parameter: D (effective phase-diffusion / sector-escape rate)
- No post-hoc tuning or configuration-specific refits
- Same public API shape as models/standard_overlap.py

Model structure (Phase-1′):
- The observable HOM dip is modeled as:
      C(tau) = baseline * [1 - A * Lambda(tau) * S(D, T_eff(tau))]
  where:
    baseline: far-delay coincidence level (fixed from data, per configuration)
    A: amplitude factor (NOT free; computed from anchor fit or fixed policy)
    Lambda(tau): overlap weight capturing "no-interaction at large delay"
    S(D, T_eff): survival/admissibility probability over effective window

For Phase-1′ we enforce a single free parameter by absorbing all scale into D
and/or using an anchor-calibrated amplitude policy. The analysis layer chooses
the policy; this module provides the primitives.

Important:
- This is not claimed to be "beyond QM"; it is a mechanistic alternative
  parameterization intended to be falsifiable against published datasets.
"""

from dataclasses import dataclass
import numpy as np
import math


@dataclass(frozen=True)
class SectorParams:
    """
    Parameters for the phase-history sector-survival model.

    Exactly one free parameter is allowed for Phase-1′.

    Attributes
    ----------
    D : float
        Effective phase diffusion / sector-escape rate. Units depend on the
        definition of T_eff (ps vs s) and are handled consistently by the
        analysis code. For Phase-1′, keep units explicit and fixed.
    """
    D: float


def _phi(x: np.ndarray) -> np.ndarray:
    """
    Standard normal CDF Φ(x) implemented without SciPy.
    numpy does not expose erf; use math.erf and vectorize safely.
    """
    x_arr = np.asarray(x, dtype=float)
    # math.erf is scalar; apply elementwise
    flat = x_arr.ravel()
    out = np.empty_like(flat, dtype=float)
    inv_sqrt2 = 1.0 / np.sqrt(2.0)
    for i, v in enumerate(flat):
        out[i] = 0.5 * (1.0 + math.erf(v * inv_sqrt2))
    out = out.reshape(x_arr.shape)
    # Preserve scalar return type if input was scalar
    if np.isscalar(x):
        return float(out.reshape(-1)[0])
    return out


def survival_prob_absorbing_barrier(
    D: float,
    t: np.ndarray,
    *,
    barrier: float = np.pi,
    n_terms: int = 3,
) -> np.ndarray:
    """
    Survival probability for 1D Brownian motion with absorbing barriers at ±barrier.

    S(t) = P( sup_{0<=u<=t} |X(u)| < barrier ), for X(0)=0, Var[X(t)] = 2 D t.

    Uses the reflection-principle / eigenfunction series (as discussed in the
    locked expert exchange). A practical truncated series is used:

      S(t) = Σ_{n=-∞}^{∞} [Φ((2n+1)B / sqrt(2Dt)) - Φ((2n-1)B / sqrt(2Dt))]

    where B = barrier.

    Parameters
    ----------
    D : float
        Diffusion coefficient (must be > 0).
    t : ndarray
        Times (same units used throughout; must be >= 0).
    barrier : float
        Barrier location in phase units; Phase-1′ locks this to π.
    n_terms : int
        Number of positive/negative terms to include on each side (n=0, ±1,...±n_terms).

    Returns
    -------
    S : ndarray
        Survival probabilities in [0, 1].
    """
    t = np.asarray(t, dtype=float)
    S = np.ones_like(t)

    # Handle edge cases
    if D <= 0:
        # D=0 => no diffusion => always survive (never crosses)
        return np.ones_like(t)

    # Avoid division by zero at t=0
    eps = 1e-30
    denom = np.sqrt(2.0 * D * np.maximum(t, eps))

    B = float(barrier)

    # Truncated symmetric sum over n = -n_terms ... +n_terms
    total = np.zeros_like(t)
    for n in range(-n_terms, n_terms + 1):
        a = (2 * n + 1) * B / denom
        b = (2 * n - 1) * B / denom
        total += (_phi(a) - _phi(b))

    # Clamp numerically
    S = np.clip(total, 0.0, 1.0)
    return S


def lambda_overlap_weight(
    tau_ps: np.ndarray,
    sigma_ps: float,
    *,
    kind: str = "gaussian",
) -> np.ndarray:
    """
    Overlap weight Λ(tau) enforcing the physical limit: no HOM effect at large delay.

    For Phase-1′ we use a conservative Gaussian form by default:
        Λ(tau) = exp(-tau^2 / (4 sigma^2))

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in picoseconds.
    sigma_ps : float
        Width parameter in ps (fixed per configuration).
    kind : str
        Currently supports "gaussian". Other kinds can be added only with an
        explicit protocol amendment.

    Returns
    -------
    Lambda : ndarray
        Weight in [0, 1].
    """
    tau_ps = np.asarray(tau_ps, dtype=float)
    if kind != "gaussian":
        raise ValueError("Only kind='gaussian' is permitted in Phase-1′.")
    return np.exp(-(tau_ps ** 2) / (4.0 * sigma_ps ** 2))


def t_eff_ps(
    tau_ps: np.ndarray,
    sigma_mode_ps: float,
    sigma_jitter_ps: float,
) -> np.ndarray:
    """
    Effective interaction / co-presence window T_eff(τ) in ps.

    Locked Phase-1′ operational definition:
      T_eff^2(τ) = T_mode^2(τ) + sigma_jitter^2

    Here we provide a simple, monotone-decreasing T_mode(τ) proxy consistent with:
    - T_mode(0) finite
    - T_mode(|τ|→∞) → 0

    Conservative default (Gaussian overlap proxy):
      T_mode(τ) = sqrt(2) * sigma_mode / sqrt(1 + (τ / (2 sigma_mode))^2)

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in ps.
    sigma_mode_ps : float
        Mode temporal width (ps), derived from the dataset/config policy.
    sigma_jitter_ps : float
        Detector timing jitter (ps), fixed by dataset.

    Returns
    -------
    T_eff : ndarray
        Effective window (ps).
    """
    tau_ps = np.asarray(tau_ps, dtype=float)
    sigma_mode_ps = float(sigma_mode_ps)
    sigma_jitter_ps = float(sigma_jitter_ps)

    # Monotone decay; bounded and nonnegative
    denom = np.sqrt(1.0 + (tau_ps / (2.0 * sigma_mode_ps)) ** 2)
    T_mode = (np.sqrt(2.0) * sigma_mode_ps) / denom

    T_eff = np.sqrt(T_mode ** 2 + sigma_jitter_ps ** 2)
    return T_eff


def hom_coincidence_rate(
    tau_ps: np.ndarray,
    params: SectorParams,
    *,
    sigma_mode_ps: float,
    sigma_jitter_ps: float,
    baseline: float,
    amplitude: float = 1.0,
    barrier: float = np.pi,
    n_terms: int = 3,
) -> np.ndarray:
    """
    Compute predicted HOM coincidence rate under the sector-survival model.

    Model form (Phase-1′):
        C(tau) = baseline * [1 - amplitude * Λ(tau) * S(D, T_eff(tau))]

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in ps.
    params : SectorParams
        Model parameters (single free parameter D).
    sigma_mode_ps : float
        Mode width in ps (fixed per configuration).
    sigma_jitter_ps : float
        Detector jitter in ps (fixed by dataset).
    baseline : float
        Far-delay coincidence level (fixed from data, per configuration).
    amplitude : float
        Multiplicative amplitude. Phase-1′ policy must ensure this is not a free
        parameter (e.g., fixed to 1, or computed from anchor-only calibration).
    barrier : float
        Absorbing barrier (phase units). Phase-1′ locks this to π.
    n_terms : int
        Series truncation for survival probability.

    Returns
    -------
    C_pred : ndarray
        Predicted coincidence rate.
    """
    tau_ps = np.asarray(tau_ps, dtype=float)
    D = float(params.D)

    # Overlap weight and effective window
    Lambda = lambda_overlap_weight(tau_ps, sigma_mode_ps, kind="gaussian")
    Teff = t_eff_ps(tau_ps, sigma_mode_ps=sigma_mode_ps, sigma_jitter_ps=sigma_jitter_ps)

    # Survival probability in phase space; t is in ps here, so D must be in phase^2 / ps
    S = survival_prob_absorbing_barrier(D, Teff, barrier=barrier, n_terms=n_terms)

    C = baseline * (1.0 - float(amplitude) * Lambda * S)
    return C


def fit_anchor(
    tau_ps: np.ndarray,
    C_obs: np.ndarray,
    *,
    sigma_mode_ps: float,
    sigma_jitter_ps: float,
    barrier: float = np.pi,
    n_terms: int = 3,
    amplitude_policy: str = "fixed_one",
) -> SectorParams:
    """
    Fit the single parameter D on the anchor configuration.

    IMPORTANT:
    - This function fits only D.
    - Any amplitude handling must be policy-fixed (not a second free parameter).
      The simplest Phase-1′ policy is amplitude=1.0 (amplitude_policy='fixed_one').

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in ps.
    C_obs : ndarray
        Observed coincidence rates.
    sigma_mode_ps : float
        Mode width in ps (fixed).
    sigma_jitter_ps : float
        Detector jitter in ps (fixed).
    barrier : float
        Absorbing barrier in phase units; locked to π for Phase-1′.
    n_terms : int
        Series truncation terms for survival probability.
    amplitude_policy : str
        Must be 'fixed_one' for Phase-1′ unless an explicit amendment is made.

    Returns
    -------
    params : SectorParams
        Fitted D.
    """
    if amplitude_policy != "fixed_one":
        raise ValueError("Phase-1′ requires amplitude_policy='fixed_one' (no extra free params).")

    tau_ps = np.asarray(tau_ps, dtype=float)
    C_obs = np.asarray(C_obs, dtype=float)

    # Baseline from wings (conservative; same approach as baseline model)
    wing_mask = np.abs(tau_ps) > 0.8 * np.max(np.abs(tau_ps))
    baseline = np.mean(C_obs[wing_mask])

    # Target normalized dip fraction: y(tau) = (baseline - C_obs)/baseline
    # Model predicts: y_hat(tau) = Λ(tau) * S(D, T_eff(tau))
    y = np.clip((baseline - C_obs) / baseline, 0.0, 1.0)

    Lambda = lambda_overlap_weight(tau_ps, sigma_mode_ps, kind="gaussian")
    Teff = t_eff_ps(tau_ps, sigma_mode_ps=sigma_mode_ps, sigma_jitter_ps=sigma_jitter_ps)

    # Define a simple 1D grid search over D (robust and transparent).
    # Analysis layer may replace with least_squares, but must keep D as the only parameter.
    # D units: phase^2 / ps (since Teff is ps and Var = 2 D t)
    D_grid = np.logspace(-6, 2, 400)  # wide, conservative grid; fixed before seeing outcomes

    best_D = None
    best_sse = np.inf

    for D in D_grid:
        S = survival_prob_absorbing_barrier(D, Teff, barrier=barrier, n_terms=n_terms)
        y_hat = np.clip(Lambda * S, 0.0, 1.0)
        sse = float(np.sum((y - y_hat) ** 2))
        if sse < best_sse:
            best_sse = sse
            best_D = float(D)

    return SectorParams(D=best_D)


def predict(
    tau_ps: np.ndarray,
    params: SectorParams,
    *,
    sigma_mode_ps: float,
    sigma_jitter_ps: float,
    baseline: float,
    amplitude: float = 1.0,
    barrier: float = np.pi,
    n_terms: int = 3,
) -> np.ndarray:
    """
    Generate predictions for non-anchor configurations without refitting.

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in ps.
    params : SectorParams
        Fitted parameters from anchor.
    sigma_mode_ps : float
        Mode width in ps for the configuration.
    sigma_jitter_ps : float
        Detector jitter in ps (fixed).
    baseline : float
        Far-delay coincidence level for the configuration.
    amplitude : float
        Must remain policy-fixed for Phase-1′ (default 1.0).
    barrier : float
        Locked π threshold in phase units.
    n_terms : int
        Series truncation for survival probability.

    Returns
    -------
    C_pred : ndarray
        Predicted coincidence rate.
    """
    return hom_coincidence_rate(
        tau_ps,
        params,
        sigma_mode_ps=sigma_mode_ps,
        sigma_jitter_ps=sigma_jitter_ps,
        baseline=baseline,
        amplitude=amplitude,
        barrier=barrier,
        n_terms=n_terms,
    )