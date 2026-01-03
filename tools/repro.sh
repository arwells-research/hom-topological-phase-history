#!/usr/bin/env bash
set -euo pipefail

# Phase-1′ reproducibility runner (no hidden steps).
# Runs: fit anchor -> predict others -> residuals -> stats
#
# Usage:
#   ./tools/repro.sh --data-root data/processed/attosecond_hom_phase2 --out-root outputs/phase2 --fig-root figures/phase2
#
# Outputs:
#   <out-root>/fit_anchor_results.json
#   <out-root>/predictions/
#   <out-root>/residuals/
#   <out-root>/stats/

usage() {
  cat <<'USAGE'
Usage:
  ./tools/repro.sh --data-root <path> [--sigma-mode-ps <ps>] [--sigma-jitter-ps <ps>] [--out-root <path>] [--fig-root <path>]

Required:
  --data-root <path>         Directory containing input CSVs

Optional:
  --sigma-mode-ps <ps>       Fixed mode temporal width (ps). If omitted, fit_anchor computes a conservative proxy.
  --sigma-jitter-ps <ps>     Detector jitter (ps). Default: 0.0
  --out-root <path>          Output root. Default: outputs/phase1
  --fig-root <path>          Figure root. Default: figures
  -h, --help                 Show this help
USAGE
}

OUT_ROOT="outputs/phase1"
FIG_ROOT="figures"
DATA_ROOT=""
SIGMA_MODE_PS=""
SIGMA_JITTER_PS="0.0"

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0;;    
    --data-root)
      DATA_ROOT="$2"; shift 2;;
    --sigma-mode-ps)
      SIGMA_MODE_PS="$2"; shift 2;;
    --sigma-jitter-ps)
      SIGMA_JITTER_PS="$2"; shift 2;;
    --out-root)
      OUT_ROOT="$2"; shift 2;;
    --fig-root)
      FIG_ROOT="$2"; shift 2;;
    *)
      echo "Unknown arg: $1" >&2
      echo "" >&2
      usage >&2      
      exit 2;;
  esac
done

if [[ -z "${DATA_ROOT}" ]]; then
  echo "ERROR: --data-root is required" >&2
  exit 2
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

echo "Repo root: ${ROOT_DIR}"
echo "Data root: ${DATA_ROOT}"
echo "Out root: ${OUT_ROOT}"
echo "Fig root: ${FIG_ROOT}"

mkdir -p "${OUT_ROOT}"
mkdir -p "${FIG_ROOT}"
 

FIT_JSON="${OUT_ROOT}/fit_anchor_results.json"
PRED_DIR="${OUT_ROOT}/predictions"
RESID_DIR="${OUT_ROOT}/residuals"
STATS_DIR="${OUT_ROOT}/stats"
OVERLAY_DIR="${FIG_ROOT}/dips_overlay"
RESID_PLOT_DIR="${FIG_ROOT}/residuals"

echo ""
echo "== 1) Fit anchor =="
if [[ -n "${SIGMA_MODE_PS}" ]]; then
  python -m analysis.fit_anchor \
    --data-root "${DATA_ROOT}" \
    --sigma-mode-ps "${SIGMA_MODE_PS}" \
    --sigma-jitter-ps "${SIGMA_JITTER_PS}" \
    --output "${FIT_JSON}"
else
  python -m analysis.fit_anchor \
    --data-root "${DATA_ROOT}" \
    --sigma-jitter-ps "${SIGMA_JITTER_PS}" \
    --output "${FIT_JSON}"
fi

echo ""
echo "== 2) Predict others =="
python -m analysis.predict_others \
  --data-root "${DATA_ROOT}" \
  --fit-json "${FIT_JSON}" \
  --output-dir "${PRED_DIR}"

echo ""
echo "== 3) Residuals =="
python -m analysis.residuals \
  --pred-dir "${PRED_DIR}" \
  --out-dir "${RESID_DIR}"

echo ""
echo "== 4) Stats =="
python -m analysis.stats \
  --resid-dir "${RESID_DIR}" \
  --out-dir "${STATS_DIR}"

echo ""
echo "== 5) Plots (overlays + residuals) =="
python -m analysis.plot_overlays --pred-dir "${PRED_DIR}" --out-dir "${OVERLAY_DIR}"
python -m analysis.plot_residuals --resid-dir "${RESID_DIR}" --out-dir "${RESID_PLOT_DIR}"

echo ""
echo "== 6) Region-sliced RMSE =="
python -m analysis.region_rmse --pred-dir "${PRED_DIR}" --out-csv "${STATS_DIR}/region_rmse.csv"


echo ""
echo "DONE."
echo "Key outputs:"
echo "  - ${OUT_ROOT}/fit_anchor_results.json"
echo "  - ${OUT_ROOT}/predictions/index.json"
echo "  - ${OUT_ROOT}/residuals/index.json"
echo "  - ${OUT_ROOT}/stats/summary.json"