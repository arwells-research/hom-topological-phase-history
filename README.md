## Status: Closed (Resolved Boundary)

This repository documents a **completed empirical benchmark** evaluating
phase-history (sector-survival) models applied to **Hong–Ou–Mandel (HOM)
coincidence-rate envelopes**.

Across both **topological (Phase-1′)** and **non-topological (Phase-2)**
regimes, standard overlap-based modeling was found sufficient under
locked, one-parameter constraints. The tested phase-history formulation
does **not** add predictive power for this observable class.

This line of investigation is therefore considered **closed**.

---

# HOM Phase-History Benchmark  
*(Coincidence-Rate Envelopes)*

**Author:** A. R. Wells  
**Affiliation:** Dual-Frame Research Group  
**License:** MIT  

---

## Purpose and Scope

This repository serves as the **archival record** of a preregistered,
falsifiable empirical test asking:

Does a phase-history (sector-survival) mechanism explain measurable
structure in Hong–Ou–Mandel coincidence-rate envelopes beyond standard
overlap geometry?

The benchmark was designed explicitly as a **mechanism-discrimination
test**, not a reinterpretation exercise, and was executed under strictly
locked protocols to avoid post-hoc flexibility.

For a constructive, self-contained demonstration that Hong–Ou–Mandel interference can arise from deterministic phase-diffusion mechanisms within Dual-Frame Theory—independent of empirical model-comparison claims—see the companion repository hom-phase-diffusion

---

## Datasets and Phases

The question was tested across **two complementary experimental regimes**:

### Phase-1′ — Topological HOM
- Dataset: Ehrhardt et al., *Science* (2024)  
  *Topological Hong–Ou–Mandel interference*
- High signal-to-noise, topologically protected interference
- Objective anchor selection (deepest dip)

### Phase-2 — Non-Topological, Attosecond HOM
- Dataset: Attosecond-resolution HOM interferometry (open numeric data)
- No topological protection
- Independent anchor selection using the same rule

Both phases used identical modeling constraints and evaluation logic.

---

## Locked Benchmark Protocol (Summary)

Across both phases:

- Anchor rule: deepest dip (objective, data-driven)
- Models tested:
  - Standard overlap model (1 free parameter)
  - Sector-survival model (1 free parameter)
- Fit policy:
  - Fit anchor only
  - Predict all other configurations with **no refitting**
- Evaluation:
  - Global error metrics (RMSE / χ²)
  - Structured residual diagnostics (dip center vs envelope)

All protocol details are documented in:

- protocol_phase1_prime.md
- notes/protocol_phase2_attosecond_hom.md

No protocol changes were made after execution.

---

## Results (Summary)

Across both experimental regimes:

- The **standard overlap model** consistently reproduced HOM coincidence
  envelopes under a single-parameter constraint.
- The **sector-survival model** converged to a large-diffusion regime
  without improving predictive performance.
- No systematic region (dip center, shoulder, or envelope) exhibited
  stable sector-dominant behavior without refitting.

Concise results summaries are provided in:

- notes/phase1_results_summary.md
- notes/phase2_results_summary.md

Together, these results establish a **cross-regime boundary**: phase-history
effects, as formulated here, do not manifest at the level of HOM
coincidence-rate envelopes.

---

## Repository Contents

This repository preserves **source, protocol, and results documentation**.
Generated outputs are reproducible but not committed.

    hom-topological-phase-history/
    ├── README.md
    ├── environment/                 # Reproducible Python environment
    ├── models/                      # Standard overlap & sector-survival models
    ├── analysis/                    # Anchor fitting, prediction, diagnostics
    ├── tools/repro.sh               # End-to-end reproducibility runner
    ├── data/
    │   ├── raw/                     # Published experimental CSVs
    │   └── processed/               # Deterministic adapters (Phase-2)
    ├── notes/                       # Protocols and results summaries
    ├── outputs/                     # Local (not committed) results
    └── figures/                     # Local (not committed) plots

---

## Reproducibility

Create a virtual environment and install dependencies:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -U pip
    pip install -r environment/requirements.txt

### Phase-1′ (Topological HOM)

    ./tools/repro.sh --data-root data/raw/ehrhardt2024

### Phase-2 (Attosecond HOM)

    ./tools/repro.sh \
      --data-root data/processed/attosecond_hom_phase2 \
      --out-root outputs/phase2 \
      --fig-root figures/phase2

These commands regenerate all reported tables and figures.

---

## Interpretation and Reuse

This repository is an **open scholarly release** documenting a completed
empirical test with a null outcome.

Reuse, extension, and methodological comparison are permitted with
attribution. Results should be treated as a **boundary condition** when
developing or evaluating alternative phase-history formulations.

---

## License

MIT License. See LICENSE.