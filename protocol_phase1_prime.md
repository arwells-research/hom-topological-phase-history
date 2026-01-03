# Phase-1′ Locked Protocol  
**HOM Topological Phase-History Benchmark**

**Author:** A. R. Wells  
**Affiliation:** Dual-Frame Research Group  
**Status:** Locked (no further changes permitted before results)  

---

## Purpose

This document specifies the **immutable Phase-1′ protocol** for evaluating whether a
phase-history sector-survival model captures measurable structure in published
Hong–Ou–Mandel (HOM) data beyond the standard overlap-convolution treatment.

This protocol is designed to meet the standards of **mature experimental physics**:

- sharp hypotheses,
- minimal free parameters,
- no post-hoc flexibility,
- and clear success / failure criteria.

Once execution begins, **this protocol may not be altered**.

---

## Dataset

**Primary dataset:**  
Ehrhardt *et al.*, *Topological Hong–Ou–Mandel interference*, Science (2024)

- Open numeric data bundle (CSV / TXT)
- Coincidence rate vs delay curves
- Multiple physically distinct configurations
- No post-selective filtering treated as physical filtering

**Data handling rules:**

- Raw files placed under `data/raw/ehrhardt2024/`
- Raw files are **read-only**
- Any schema adapters must be deterministic and logged
- No smoothing, rebinning, or interpolation

---

## Anchor Selection

**Anchor criterion:**  
The **deepest HOM dip** among the available curves.

**Operationalization:**

- The anchor curve is identified *before fitting*
- Configured explicitly (default: `FIG_3B.csv`)
- Exactly **one curve only** is used for fitting

The anchor selection itself is not optimized or revisited.

---

## Models Under Test

### Model A — Standard Overlap Baseline

Represents the conventional quantum-optics treatment:

- Coincidence suppression arises from wavepacket overlap
- Single free parameter: **overall scale**
- No additional shape parameters

Purpose: conservative, community-standard reference.

---

### Model B — Phase-History Sector-Survival

Alternative mechanistic model:

- Coincidences suppressed when joint phase histories remain within
  an admissibility sector
- Survival probability determined by phase diffusion
- Single free parameter: **D** (effective diffusion / sector-leakage rate)

**Fixed (locked):**

- Barrier threshold: π (geometric half-period)
- Amplitude: fixed to unity (no fitted prefactor)
- Series truncation: symmetric ±3 terms
- No refits across configurations

---

## Free Parameters (Strict)

Exactly **one** free parameter per model:

| Model | Parameter | Fit location |
|-----|----------|--------------|
| Standard overlap | scale | anchor only |
| Sector-survival | D | anchor only |

No other parameters may be adjusted, fitted, or absorbed.

---

## Fixed Quantities

Locked before execution:

- Barrier threshold = π  
- Baseline estimation = symmetric outer-wing mean (same for both models)
- Detector jitter handling = fixed if documented, else zero
- σ_mode (temporal width) = fixed per dataset documentation or declared proxy
- No hidden normalization or rescaling

All fixed values are recorded in `config/phase1_lock.yaml`.

---

## Prediction Phase

After anchor fitting:

- All remaining curves are **predicted without refitting**
- Only per-curve baseline differs (same estimation rule)
- No curve-specific parameters permitted

---

## Residuals and Statistics

Computed for **both models**:

- Raw residuals:  
  `r = C_obs − C_pred`
- Normalized residuals if errors are available
- RMSE per curve
- χ² and reduced χ² where applicable
- Δχ² = χ²_overlap − χ²_sector

All statistics are descriptive; no cherry-picking.

---

## Success Criteria (Any One Sufficient)

Phase-1′ is considered **positive** if *any* of the following occur:

1. **Systematic residual structure** (≈2–3% or larger) favoring one model
2. **Stable single-parameter prediction** across configurations where the other model requires refitting
3. **Distinctive saturation or tail behavior** matching one model consistently
4. **Correct scaling under configuration change** captured by one model only

---

## Failure Criteria

Phase-1′ is considered **null** if:

- Both models fit equally within noise
- Residuals appear random
- The alternative model requires refitting
- No distinctive, repeatable structure is observed

Null results are **scientifically valid** outcomes.

---

## Reporting Requirements

Any report or paper must include:

- Explicit statement of the locked protocol
- All fitted parameter values with uncertainty
- Overlay plots for all curves
- Full residual plots
- χ² tables for both models
- Clear statement of outcome category (positive / marginal / null)

No selective presentation.

---

## Amendments

No amendments are permitted once analysis begins.

Any deviation invalidates Phase-1′ and must be documented as a new phase.

---

## Final Note

This protocol is intentionally conservative.

It exists not to promote a model, but to determine—cleanly and honestly—whether
the data contain structure that distinguishes mechanisms.

Once execution begins, **the data speak**.