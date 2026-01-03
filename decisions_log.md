# Decisions Log — Phase-1′

**Project:** hom-topological-phase-history  
**Author:** A. R. Wells  
**Affiliation:** Dual-Frame Research Group  

This document records the **non-algorithmic decisions** made during the
setup of Phase-1′. Its purpose is transparency, not justification after
the fact.

Once recorded here, decisions are considered **final** for Phase-1′.

---

## Decision 1 — Separate Repository from `hom-phase-diffusion`

**Decision:**  
Phase-1′ is implemented in a *new sibling repository* rather than as a
subdirectory of `hom-phase-diffusion`.

**Rationale:**  
- `hom-phase-diffusion` is a closed, generative, simulation-only repository
  with no external data dependencies.
- Phase-1′ is an empirical benchmark requiring external experimental data.
- Mixing these roles would blur claims, complicate reproducibility,
  and create ambiguity in interpretation.
- A separate repository preserves the integrity of both projects.

**Status:** Locked

---

## Decision 2 — Dataset Selection

**Decision:**  
Use the Ehrhardt et al. *Science (2024)* dataset on **Topological
Hong–Ou–Mandel interference** as the sole dataset for Phase-1′.

**Rationale:**  
- Provides open, downloadable, machine-readable experimental data.
- Includes true HOM coincidence-rate–vs–delay curves.
- Experimental variations are **physical**, not post-selective.
- Dataset quality, documentation, and error reporting exceed available
  alternatives.

**Alternatives Considered:**  
- Santori et al. (2002): insufficient numeric resolution.
- Gerrits et al. (2015): post-selective spectral filtering.
- Kim et al. (2006): no fully published raw delay curves.
- Various Figshare/Zenodo datasets: indirect or simulated.

**Status:** Locked

---

## Decision 3 — Phase Scope (Phase-1′)

**Decision:**  
Restrict Phase-1′ to **one dataset and one experimental knob**.

**Rationale:**  
- Minimizes degrees of freedom.
- Prevents dilution of statistical power.
- Ensures a clean falsifiability test.
- Additional datasets or observables are deferred unless Phase-1′
  demonstrates predictive value.

**Status:** Locked

---

## Decision 4 — Anchor Curve Selection

**Decision:**  
Select the **deepest HOM dip** (minimum coincidence rate) as the anchor
configuration.

**Implementation:**  
- Anchor curve: **FIG_3B**
- All model parameters are fitted **only** on this curve.

**Rationale:**  
- The deepest dip is the most discriminating configuration for saturation
  and residual structure.
- Anchoring on the strongest effect reduces the risk of false positives
  driven by noise.
- The anchor selection criterion is objective and data-independent.

**Status:** Locked

---

## Decision 5 — Parameter Budget

**Decision:**  
Allow **exactly one free parameter** per model.

**Details:**  
- Standard model: single effective overlap / scale parameter.
- Phase-history model: single effective diffusion or sector-escape rate D.

**Rationale:**  
- Prevents hidden flexibility.
- Forces true cross-configuration prediction.
- Ensures symmetry between models.

**Status:** Locked

---

## Decision 6 — Evaluation Metrics

**Decision:**  
Use **residual structure and χ²** as primary evaluation metrics, with
optional information criteria (AIC/BIC) as secondary checks.

**Rationale:**  
- χ² provides quantitative goodness-of-fit.
- Residual structure reveals systematic deviations.
- Information criteria help detect overfitting without adding assumptions.

**Status:** Locked

---

## Decision 7 — Outcome Neutrality

**Decision:**  
Explicitly accept **positive, marginal, or null outcomes** as valid
scientific results.

**Rationale:**  
- Phase-1′ is a falsification-oriented benchmark.
- A null result defines a domain boundary.
- Avoids confirmation bias or selective continuation.

**Status:** Locked

---

## Amendment Policy

No decisions recorded in this document may be altered for Phase-1′.

Any change requires:
- a new protocol document,
- explicit versioning,
- and written justification.

---

## End of Decisions Log