# Phase-2 Protocol: Non-Topological Attosecond-Resolution HOM

**Project:** HOM Phase-History Benchmark  
**Author:** A. R. Wells  
**Affiliation:** Dual-Frame Research Group  
**Status:** Phase-2 preregistered protocol (execution pending)

---

## Motivation

Phase-1′ evaluated phase-history (sector-survival) effects in a **topologically protected**
Hong–Ou–Mandel (HOM) interferometer and established a **spatially resolved boundary**:

- phase-history effects persist at the dip center,
- but are suppressed in the globally protected envelope.

Phase-2 tests the hypothesis that this suppression is **topology-dependent**, and that
in **non-topological HOM configurations**, phase-history effects extend beyond the dip
center and modify the envelope structure in a way not captured by standard overlap models
under equivalent parameter constraints.

---

## Phase-2 Hypothesis (H2)

**H2 — Topological Suppression Boundary of Phase-History Effects**

> Phase-history (sector-survival) effects in Hong–Ou–Mandel interference are localized
> suppression phenomena that persist at points of maximal destructive interference but
> are globally suppressed by topological protection. When topological protection is
> absent, these effects extend into the envelope and produce measurable deviations
> from standard overlap-based predictions.

---

## Dataset

**Source:**  
Attosecond-resolution Hong–Ou–Mandel interferometry dataset  
(open numeric data bundle)

**Relevant files:**  
- `fig2a`
- `fig2b`
- `fig2c`

Each file contains numeric series including:
- stage delay (ps),
- experimental coincidence counts (s⁻¹),
- auxiliary estimation diagnostics (not used in Phase-2-A).

**Excluded:**  
- `fig2d` (precision/estimator diagnostic; not a physical HOM dip envelope).

---

## Anchor Selection (Locked)

Anchor selection follows the **same deterministic criterion as Phase-1′**:

> **Anchor = the commensurate coincidence-rate vs delay curve with the deepest observed dip.**

Applying this rule:
- `fig2a`, `fig2b`, and `fig2c` are commensurate HOM dip scans.
- `fig2d` is excluded due to lack of a physical envelope (flat coincidence with a single near-zero artifact).

Among eligible curves, `fig2c` exhibits the lowest coincidence minimum and is therefore
selected as the Phase-2 anchor.

All delay axes are deterministically centered such that:
\[
\tau = 0 \quad \text{at the dip minimum of fig2c}.
\]

No fitted delay offset is permitted.

---

## Models Tested

1. **Standard Overlap Model**
   - One free parameter: global scale
   - Conventional wavepacket overlap formulation

2. **Sector-Survival (Phase-History) Model**
   - One free parameter: diffusion/survival parameter \(D\)
   - Encodes admissibility of phase-history trajectories

No additional parameters, noise terms, or envelope modifiers are permitted.

---

## Fit and Prediction Policy (Locked)

- Fit **exactly one parameter** on the anchor curve (`fig2c`) only.
- Predict all other configurations (`fig2a`, `fig2b`) **without refitting**.
- No per-curve normalization, amplitude tuning, or delay adjustment.

---

## Diagnostics and Evaluation

Evaluation uses **both global and region-resolved diagnostics**:

### Global metrics
- RMSE
- χ² (if applicable)

### Region-resolved diagnostics
Using a fixed, symmetric window:
- **Center:** \(|\tau| \le 0.25\,\mathrm{ps}\)
- **Envelope:** \(|\tau| > 0.25\,\mathrm{ps}\)

Metrics reported separately for each region:
- RMSE
- mean residual
- maximum absolute residual

This mirrors the Phase-1′-B diagnostic structure.

---

## Success and Falsification Criteria

**Evidence supporting H2 requires all of the following:**
1. Sector-survival agreement extends beyond the dip center into the envelope region.
2. The sector parameter remains stable across configurations (no refitting).
3. Standard overlap fails to reproduce the same structure without retuning.

**H2 is falsified if:**
- Standard overlap matches both center and envelope within experimental precision using a single parameter, and
- Sector-survival fails to show expanded agreement beyond the dip center.

Partial or localized agreement alone is insufficient.

---

## Scope and Non-Claims

Phase-2 does **not** claim:
- deviation from quantum mechanics,
- violation of bosonic symmetry,
- universal superiority of phase-history models.

It tests a **conditional, regime-dependent mechanism** under controlled constraints.

---

## Status

This protocol is preregistered and locked.

No analysis code will be executed until this document is finalized.