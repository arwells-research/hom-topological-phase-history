# Phase-2 Results Summary  
**Non-Topological Attosecond-Resolution HOM Benchmark**

**Author:** A. R. Wells  
**Affiliation:** Dual-Frame Research Group  
**Dataset:** Attosecond-resolution Hong–Ou–Mandel interferometry (FIG 2a–2c)  
**Status:** Phase-2 complete (null result; H2 falsified)

---

## Objective

Phase-2 tested whether **phase-history (sector-survival) effects**, previously observed to be
localized and globally suppressed in a *topologically protected* HOM interferometer
(Phase-1′), would **extend beyond the dip center** in a **non-topological** HOM configuration.

The study evaluated the preregistered **Phase-2 hypothesis (H2)** under a strictly locked,
one-parameter, no-refit protocol, using attosecond-resolution coincidence-versus-delay data.

---

## Protocol Summary (Locked)

- **Dataset:** Attosecond-resolution HOM interferometry (open numeric data)
- **Eligible curves:** FIG 2a, FIG 2b, FIG 2c  
  (FIG 2d excluded as a precision/estimator diagnostic, not a physical HOM envelope)
- **Anchor:** FIG 2c (deepest commensurate dip)
- **Models tested:**
  - Standard overlap model (1 free parameter: scale)
  - Sector-survival model (1 free parameter: diffusion parameter \(D\))
- **Fit policy:**  
  - Fit anchor only  
  - Predict remaining curves without refitting
- **Delay centering:** Deterministic (τ = 0 at anchor dip minimum)
- **Diagnostics:**  
  - Global RMSE  
  - Region-resolved RMSE (center vs shoulder/envelope)

No protocol changes were made after execution.

---

## Global Results

Across all three curves, **standard overlap modeling outperformed the sector-survival model**
under the single-parameter constraint.

Representative global RMSE values (mapped Phase-2 staging):

- Overlap RMSE: \( \sim 370–440 \)
- Sector-survival RMSE: \( \sim 730–835 \)

The sector-survival model again converged to a **large-\(D\)** regime (\(D \approx 100\)),
indicating compensatory leakage rather than structural agreement.

---

## Region-Resolved Diagnostics

Region windows were fixed a priori:

- **Center:** \(|\tau| \le 0.25\ \mathrm{ps}\)
- **Shoulder/Envelope:** \(0.25 < |\tau| \le 0.8\ \mathrm{ps}\)

### Dip center

For all three curves:

- **Overlap RMSE < Sector-survival RMSE**
- Sector-survival underperformed by a large margin at the dip center

This contrasts with Phase-1′, where sector-survival occasionally competed locally at the center.

### Shoulder / envelope

- Sector-survival showed **no systematic advantage**
- Small RMSE differences were mixed in sign and minor in magnitude
- No consistent expansion of sector-dominant regions beyond the dip center was observed

No outer “wing” region was populated in this dataset, consistent with its delay range.

---

## Interpretation

Under a preregistered Phase-2 protocol and in the **absence of topological protection**:

- Phase-history sector-survival effects **do not extend beyond the dip center**
- The standard overlap model remains **sufficient to describe both center and envelope**
  under a single-parameter constraint
- Removal of topological protection does **not** induce a qualitative regime transition
  favoring phase-history dominance

The characteristic Phase-1′ failure mode of the sector-survival model
(large-\(D\) saturation) persists unchanged.

---

## Phase-2 Verdict

### ❌ Phase-2 hypothesis (H2) is falsified.

The required success criteria were not met:

- No center dominance by sector-survival  
- No envelope-level expansion of sector agreement  
- No breakdown of overlap modeling under minimal constraints  

This constitutes a **clean null result**.

---

## Scientific Value

Phase-2 strengthens the overall program by establishing a **cross-regime boundary**:

| Regime | Outcome |
|------|--------|
| Topological HOM (Phase-1′) | Sector-survival suppressed globally |
| Non-topological HOM (Phase-2) | Sector-survival fails to emerge |

Together, these results indicate that **HOM envelope structure is robustly governed by
overlap geometry**, and that the tested phase-history formulation does not provide additional
predictive power for coincidence-rate interference profiles.

---

## Conclusion

Phase-2 confirms that, even in non-topological and attosecond-resolved HOM interferometry,
standard overlap-based modeling remains sufficient, and the tested phase-history
sector-survival mechanism does not capture additional measurable structure.

Further investigation of phase-history effects, if pursued, would need to target **different
observables** (e.g., estimator variance, Fisher information, or higher-order statistics)
rather than HOM coincidence envelopes.

Phase-2 is therefore concluded.