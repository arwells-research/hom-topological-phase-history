"""
standard_overlap.py

Baseline overlap-based model for Hong–Ou–Mandel (HOM) interference.

This module implements the *conventional* explanation of HOM dips based on
temporal mode overlap of two photons, including an effective scale parameter
fit on a single anchor configuration.

This file intentionally contains:
- no wavefunction formalism beyond overlap kernels,
- no hidden dataset-specific adjustments,
- no post-hoc tuning.

It serves as the conservative reference model for Phase-1′.
"""

from dataclasses import dataclass
import warnings
import numpy as np


@dataclass(frozen=True)
class OverlapParams:
    """
    Parameters for the standard overlap-based HOM model.

    Exactly one free parameter is allowed for Phase-1′.

    Attributes
    ----------
    scale : float
        Overall scale factor mapping normalized overlap to coincidence rate.
        This absorbs detector efficiency and normalization constants.
    """
    scale: float


def gaussian_overlap(tau_ps: np.ndarray, sigma_ps: float) -> np.ndarray:
    """
    Gaussian temporal mode overlap kernel.

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in picoseconds.
    sigma_ps : float
        Temporal width (standard deviation) of the wavepacket in ps.

    Returns
    -------
    overlap : ndarray
        Normalized overlap function in [0, 1].
    """
    return np.exp(-(tau_ps ** 2) / (4.0 * sigma_ps ** 2))


def hom_coincidence_rate(
    tau_ps: np.ndarray,
    params: OverlapParams,
    *,
    sigma_ps: float,
    baseline: float
) -> np.ndarray:
    """
    Compute the predicted HOM coincidence rate using an overlap-based model.

    Model form:
        C(tau) = baseline * [1 - scale * overlap(tau)]

    where:
        overlap(tau) is the normalized temporal overlap kernel.

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in picoseconds.
    params : OverlapParams
        Model parameters (single free parameter).
    sigma_ps : float
        Temporal wavepacket width (fixed per configuration).
    baseline : float
        Coincidence rate far from the dip (fixed from data).

    Returns
    -------
    C_pred : ndarray
        Predicted coincidence rate.
    """
    overlap = gaussian_overlap(tau_ps, sigma_ps)
    return baseline * (1.0 - params.scale * overlap)


def fit_anchor(
    tau_ps: np.ndarray,
    C_obs: np.ndarray,
    *,
    sigma_ps: float
) -> OverlapParams:
    """
    Fit the overlap scale parameter on the anchor configuration.

    The baseline is taken directly from the data as the mean coincidence
    rate at large |tau|.

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in picoseconds.
    C_obs : ndarray
        Observed coincidence rates.
    sigma_ps : float
        Temporal wavepacket width (fixed).

    Returns
    -------
    params : OverlapParams
        Fitted model parameters.
    """
    # Estimate baseline from the wings (conservative choice)
    wing_mask = np.abs(tau_ps) > 0.8 * np.max(np.abs(tau_ps))
    baseline = np.mean(C_obs[wing_mask])

    overlap = gaussian_overlap(tau_ps, sigma_ps)

    # Linear least-squares fit for scale parameter
    # C = baseline * (1 - scale * overlap)
    # => scale = sum(overlap * (baseline - C)) / sum(overlap^2 * baseline)
    numerator = np.sum(overlap * (baseline - C_obs))
    denominator = np.sum(overlap ** 2 * baseline)

    if (not np.isfinite(denominator)) or abs(denominator) < 1e-18:
        # This indicates the model vector collapsed to ~0 everywhere (or NaN),
        # which would make the anchor fit undefined. Fail-closed deterministically.
        warnings.warn(
            "standard_overlap.fit_anchor: denominator ~ 0; "
            "setting scale=1.0 (check sigma_ps and data integrity).",
            RuntimeWarning,
        )
        scale = 1.0
    else:
        scale = numerator / denominator

    if not np.isfinite(scale):
        warnings.warn(
            "standard_overlap.fit_anchor: non-finite scale computed; forcing scale=1.0.",
            RuntimeWarning,
        )
        scale = 1.0

    return OverlapParams(scale=scale)


def predict(
    tau_ps: np.ndarray,
    params: OverlapParams,
    *,
    sigma_ps: float,
    baseline: float
) -> np.ndarray:
    """
    Generate predictions for non-anchor configurations.

    Parameters
    ----------
    tau_ps : ndarray
        Relative delay in picoseconds.
    params : OverlapParams
        Fitted parameters from anchor.
    sigma_ps : float
        Temporal width for the new configuration.
    baseline : float
        Baseline coincidence rate for the new configuration.

    Returns
    -------
    C_pred : ndarray
        Predicted coincidence rate.
    """
    return hom_coincidence_rate(
        tau_ps,
        params,
        sigma_ps=sigma_ps,
        baseline=baseline
    )