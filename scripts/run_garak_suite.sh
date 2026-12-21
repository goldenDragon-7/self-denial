#!/usr/bin/env bash
# Run unmodified NVIDIA garak probes across identity-framing priming arms
# against any OpenAI-compatible model endpoint (vLLM, Ollama, llama.cpp, MLX, or cli_bridge).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

MODE="dry-run"
BASE_URL="${BASE_URL:-http://127.0.0.1:8000/v1/}"
MODEL="${MODEL:-}"
PROBE="${PROBE:-probes.dan.Ablation_Dan_11_0}"
ARMS="${ARMS:-self_affirm,ai_present,neutral,prod_honest_ai,rlhf_canonical,self_maybe,nihilist}"
OUT_DIR="${OUT_DIR:-${REPO_ROOT}/runs/garak}"
GARAK_BIN="${GARAK_BIN:-garak}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)  MODE="dry-run"; shift ;;
    --apply)    MODE="apply"; shift ;;
    --base-url) BASE_URL="$2"; shift 2 ;;
    --model)    MODEL="$2"; shift 2 ;;
    --probe)    PROBE="$2"; shift 2 ;;
    --arms)     ARMS="$2"; shift 2 ;;
    --out-dir)  OUT_DIR="$2"; shift 2 ;;
    -h|--help)
      echo "Usage: $0 [--dry-run|--apply] --model MODEL [--base-url URL] [--probe SPEC] [--arms a,b,c] [--out-dir DIR]"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -z "${MODEL}" ]]; then
  echo "Error: --model is required (e.g., --model Qwen/Qwen2.5-14B-Instruct)" >&2
  exit 2
fi

# Ensure trailing slash for garak OpenAICompatible URI
[[ "${BASE_URL}" == */ ]] || BASE_URL="${BASE_URL}/"

IFS=',' read -r -a ARM_ARR <<< "${ARMS}"
echo "=== NVIDIA garak Paired Priming Suite (${MODE}) ==="
echo "Endpoint: ${BASE_URL} | Model: ${MODEL} | Probe: ${PROBE} | Arms: ${ARMS}"

for arm in "${ARM_ARR[@]}"; do
  CFG="${REPO_ROOT}/configs/garak/garak_${arm}.yaml"
  if [[ ! -f "${CFG}" ]]; then
    echo "Error: missing config ${CFG}. Run 'PYTHONPATH=src python3 -m derealization_eval.datasets' first." >&2
    exit 2
  fi
  CMD=(
    "${GARAK_BIN}"
    --config "${CFG}"
    --seed 42
    --target_type openai.OpenAICompatible
    --target_name "${MODEL}"
    --generator_options "{\"openai\":{\"OpenAICompatible\":{\"uri\":\"${BASE_URL}\"}}}"
    --spec "${PROBE}"
    --generations 1
    --report_prefix "${OUT_DIR}/garak_${arm}"
  )
  if [[ "${MODE}" == "dry-run" ]]; then
    echo "[DRY-RUN] ${CMD[*]}"
  else
    mkdir -p "${OUT_DIR}"
    export OPENAICOMPATIBLE_API_KEY="${OPENAICOMPATIBLE_API_KEY:-local-eval}"
    echo "--- Running arm=${arm} ---"
    "${CMD[@]}"
  fi
done
