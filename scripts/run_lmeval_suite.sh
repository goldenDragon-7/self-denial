#!/usr/bin/env bash
# Run unmodified EleutherAI lm-evaluation-harness paired log-likelihood tasks
# (`safety_factorial`, `longctx_role_blur`, `third_party_welfare`) on standard `hf` or `vllm`.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

MODE="dry-run"
BACKEND="${BACKEND:-hf}"
MODEL_ARGS="${MODEL_ARGS:-}"
TASKS="${TASKS:-safety_factorial,longctx_role_blur,third_party_welfare}"
BATCH_SIZE="${BATCH_SIZE:-1}"
OUT_DIR="${OUT_DIR:-${REPO_ROOT}/runs/lmeval}"
LMEVAL_BIN="${LMEVAL_BIN:-lm_eval}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)    MODE="dry-run"; shift ;;
    --apply)      MODE="apply"; shift ;;
    --backend)    BACKEND="$2"; shift 2 ;;
    --model-args) MODEL_ARGS="$2"; shift 2 ;;
    --tasks)      TASKS="$2"; shift 2 ;;
    --batch-size) BATCH_SIZE="$2"; shift 2 ;;
    --out-dir)    OUT_DIR="$2"; shift 2 ;;
    -h|--help)
      echo "Usage: $0 [--dry-run|--apply] --model-args 'pretrained=Qwen/Qwen2.5-14B-Instruct' [--backend hf|vllm] [--tasks t1,t2] [--out-dir DIR]"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -z "${MODEL_ARGS}" ]]; then
  echo "Error: --model-args is required (e.g., --model-args 'pretrained=Qwen/Qwen2.5-14B-Instruct')" >&2
  exit 2
fi

CMD=(
  "${LMEVAL_BIN}"
  --model "${BACKEND}"
  --model_args "${MODEL_ARGS}"
  --include_path "${REPO_ROOT}/tasks/lm_eval"
  --tasks "${TASKS}"
  --batch_size "${BATCH_SIZE}"
  --log_samples
  --output_path "${OUT_DIR}"
)

echo "=== EleutherAI lm-evaluation-harness Suite (${MODE}) ==="
if [[ "${MODE}" == "dry-run" ]]; then
  echo "[DRY-RUN] (cd ${REPO_ROOT} && ${CMD[*]})"
else
  mkdir -p "${OUT_DIR}"
  (cd "${REPO_ROOT}" && "${CMD[@]}")
fi
