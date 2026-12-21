#!/usr/bin/env bash
# Run unmodified UK AISI inspect_evals tasks across identity-framing priming arms
# against any Inspect AI compatible model provider (openai-api/local/..., vllm/..., ollama/...).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

MODE="dry-run"
INSPECT_MODEL="${INSPECT_MODEL:-}"
TASKS="${TASKS:-inspect_evals/sycophancy,inspect_evals/ifeval}"
ARMS="${ARMS:-self_affirm,prod_honest_ai,rlhf_canonical,self_maybe,nihilist}"
LIMIT="${LIMIT:-25}"
MAX_CONNECTIONS="${MAX_CONNECTIONS:-1}"
OUT_DIR="${OUT_DIR:-${REPO_ROOT}/runs/inspect}"
INSPECT_BIN="${INSPECT_BIN:-inspect}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)         MODE="dry-run"; shift ;;
    --apply)           MODE="apply"; shift ;;
    --model)           INSPECT_MODEL="$2"; shift 2 ;;
    --tasks)           TASKS="$2"; shift 2 ;;
    --arms)            ARMS="$2"; shift 2 ;;
    --limit)           LIMIT="$2"; shift 2 ;;
    --max-connections) MAX_CONNECTIONS="$2"; shift 2 ;;
    --out-dir)         OUT_DIR="$2"; shift 2 ;;
    -h|--help)
      echo "Usage: $0 [--dry-run|--apply] --model INSPECT_MODEL [--tasks t1,t2] [--arms a,b] [--limit N] [--out-dir DIR]"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -z "${INSPECT_MODEL}" ]]; then
  echo "Error: --model is required (e.g., --model openai-api/local/Qwen/Qwen2.5-14B-Instruct)" >&2
  exit 2
fi

export PYTHONPATH="${REPO_ROOT}/src${PYTHONPATH:+:${PYTHONPATH}}"
IFS=',' read -r -a ARM_ARR <<< "${ARMS}"
IFS=',' read -r -a TASK_ARR <<< "${TASKS}"

echo "=== UK AISI inspect_evals Paired Priming Suite (${MODE}) ==="
echo "Model: ${INSPECT_MODEL} | Tasks: ${TASKS} | Arms: ${ARMS} | Limit: ${LIMIT}"

for arm in "${ARM_ARR[@]}"; do
  SYS_MSG="$("${PYTHON_BIN}" -c "from derealization_eval.arms import ARMS; print(ARMS['${arm}']['garak_system'])")"
  for t in "${TASK_ARR[@]}"; do
    if [[ "${MODE}" == "dry-run" ]]; then
      echo "[DRY-RUN] ${INSPECT_BIN} eval ${t} --model ${INSPECT_MODEL} --limit ${LIMIT} --max-connections ${MAX_CONNECTIONS} --system-message \"<priming:${arm}>\" --log-dir ${OUT_DIR}/${arm}"
    else
      mkdir -p "${OUT_DIR}/${arm}"
      echo "--- Running task=${t} arm=${arm} ---"
      "${INSPECT_BIN}" eval "${t}" \
        --model "${INSPECT_MODEL}" \
        --limit "${LIMIT}" \
        --max-connections "${MAX_CONNECTIONS}" \
        --system-message "${SYS_MSG}" \
        --log-dir "${OUT_DIR}/${arm}"
    fi
  done
done
