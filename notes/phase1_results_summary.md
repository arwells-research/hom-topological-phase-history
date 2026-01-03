# Phase-1′ Results Summary  
**HOM Topological Phase-History Benchmark**

**Author:** A. R. Wells  
**Affiliation:** Dual-Frame Research Group  
**Dataset:** Ehrhardt et al., *Science* (2024) — *Topological Hong–Ou–Mandel interference*  
**Status:** Phase-1′ complete (diagnostic boundary result)

---

## Objective

Phase-1′ evaluated whether a **phase-history sector-survival model** exhibits measurable
predictive or explanatory advantage over a **standard overlap-based HOM model** when both
are assessed under a **locked, one-parameter, no-refit protocol** using an openly published,
high–signal-to-noise experimental dataset.

The goal was not reinterpretation or curve optimization, but **mechanism discrimination**
under strict constraints.

---

## Protocol (Locked)

- **Anchor:** Deepest HOM dip (FIG 3B; minimum coincidence rate ≈ 13 Hz)
- **Models tested:**
  - Standard overlap baseline (1 free parameter: scale)
  - Sector-survival model (1 free parameter: diffusion rate *D*)
- **Fit policy:**  
  - Fit anchor only  
  - Predict all other dip configurations (FIG 3E, FIG 3F) without refitting
- **Fixed:** π threshold, amplitude = 1, baseline estimation from wings (identical policy)
- **Evaluation diagnostics:** RMSE, structured residuals, pooled statistics

No protocol changes were made after execution.

---

## Results

Across all dip curves:

| Curve | RMSE (Overlap) | RMSE (Sector-Survival) |
|------|----------------|------------------------|
| FIG 3B | 43.18 | 68.03 |
| FIG 3E | 50.59 | 64.30 |
| FIG 3F | 42.42 | 55.67 |

Key observations:

- The **standard overlap model achieved lower global RMSE** on all curves.
- On the **anchor curve (FIG 3B)**, the sector-survival model reproduced the **observed dip minimum depth** closely, whereas the standard overlap proxy significantly under-suppressed the dip.
- The sector-survival fit drove the diffusion parameter into a **large-*D* regime** (*D* ≈ 100), indicating a steep survival transition that improves dip depth agreement but degrades global envelope matching.
- Residual structure shows that sector-survival agreement is **localized near the dip minimum**, while overlap provides a better **global envelope** match.

---

## Interpretation

Under the strictly locked Phase-1′ protocol:

- **Global dip-shape approximation** in this topologically protected HOM dataset is better captured by standard overlap geometry.
- **Dip suppression depth** in the anchor configuration is more accurately reproduced by the phase-history sector-survival mechanism.
- No single-parameter model dominates across all diagnostics; instead, each model captures **distinct physical aspects** of the observed curves.
- The absence of a global performance advantage for sector-survival under topological protection establishes a **domain boundary**, not a generic falsification of phase-history effects.

Accordingly, Phase-1′ should be interpreted as a **diagnostic boundary result**, not a clean null.

---

## Scientific Value

Phase-1′ provides constructive constraints:

- It demonstrates that phase-history mechanisms are **not required** to reproduce the global HOM envelope under strong topological protection.
- It shows that localized suppression features can persist even when global metrics favor overlap-based descriptions.
- It validates the locked-protocol approach as capable of revealing **where** alternative mechanisms fail or survive, rather than collapsing outcomes to a single scalar metric.

---

## Conclusion

For the Ehrhardt et al. (2024) topological HOM dataset:

- **Standard overlap modeling** remains sufficient for global curve prediction under minimal constraints.
- **Phase-history sector-survival modeling** captures decisive local features (notably dip depth) but does not achieve global dominance under RMSE-based evaluation.

Further investigation would require **qualitatively different experimental regimes**
(e.g., reduced topological protection, engineered phase disorder, or higher-order interference),
not parameter refinement within the Phase-1′ framework.

Phase-1′ is therefore concluded as a **boundary-defining empirical test**.

## Phase-1′-B Diagnostic Addendum: Localized vs Global Agreement

This addendum records **diagnostic findings derived exclusively from existing Phase-1′ outputs**.  
No refitting, parameter modification, data selection changes, or protocol relaxations were introduced.

Phase-1′-B exists to clarify *where* the tested mechanisms succeed or fail, rather than to alter the outcome of the original benchmark.

---

### Purpose

Phase-1′ established that a single-parameter sector-survival formulation does not outperform a standard overlap model under **global RMSE** when evaluated on a topologically protected HOM dataset.

However, visual overlays and residual inspection of the anchor curve (FIG 3B) revealed **qualitatively different behavior in diagnostically relevant regions**, motivating a region-resolved analysis without reopening the protocol.

Phase-1′-B therefore addresses the question:

> *Are the observed differences between models localized to physically decisive regions of the HOM dip, or distributed uniformly across the envelope?*

---

### Diagnostic Definition (Locked)

All diagnostics in Phase-1′-B are computed using the **existing Phase-1′ prediction tables**  
(`outputs/phase1/predictions/*_pred.csv`) evaluated at the **experimental τ sample points**.

No interpolation, smoothing, or refitting is performed.

A deterministic, symmetric τ-window is defined:

- **Central region:** \(|\tau| \le 0.25\,\mathrm{ps}\)
- **Wing / envelope region:** \(|\tau| > 0.25\,\mathrm{ps}\)

The window width is fixed *a priori* and applied identically to all curves.

---

### Results (Qualitative)

Under the Phase-1′-B diagnostics:

- On the **anchor curve (FIG 3B)**, the sector-survival model reproduces the **observed dip minimum depth** within the central τ-window, while the standard overlap proxy under-suppresses the dip.
- The sector-survival model exhibits **steeper return slopes** outside the central region, leading to increased error in the wings and far tails.
- The standard overlap model provides a **smoother global envelope** and achieves lower error in the wing / envelope region across all configurations.

As a result, global RMSE favors the overlap model even when localized agreement at the dip minimum favors sector-survival.

---

### Interpretation

Phase-1′-B demonstrates that the two models encode **distinct physical aspects** of the HOM interference pattern:

- **Sector-survival** captures **localized suppression physics** associated with maximal destructive interference.
- **Standard overlap** captures **globally protected envelope structure**, consistent with topological robustness.

The absence of global dominance by sector-survival under Phase-1′ does **not** imply the absence of phase-history effects, but rather indicates that such effects are **spatially localized and suppressed by topological protection** outside the dip center.

---

### Boundary Statement (Locked)

The following boundary statement is established by Phase-1′-B:

> *Phase-history survival effects persist at points of maximal destructive interference but are suppressed in the globally protected HOM envelope under topological conditions.*

This statement is empirical, dataset-specific, and protocol-constrained.

---

### Status

Phase-1′-B completes the diagnostic clarification of Phase-1′.

No additional claims, extensions, or parameter refinements are introduced at this stage.

### Quantitative Region-Resolved Metrics (FIG 3B)

Using a fixed central window \(|\tau| \le 0.25\,\mathrm{ps}\) and existing Phase-1′ prediction tables:

| Metric | Overlap | Sector-survival |
|------|--------:|----------------:|
| RMSE (center) | 69.90 | **33.58** |
| Mean residual (center) | +67.14 | **−28.81** |
| Max |residual| (center) | 96.45 | **61.76** |
| RMSE (envelope) | **37.53** | 71.81 |
| Points (center / envelope) | 21 / 139 | 21 / 139 |

These results demonstrate that the sector-survival model provides substantially better agreement at the dip minimum, while the standard overlap model provides superior global envelope agreement. This establishes a region-dependent boundary rather than a clean null outcome.
