"""Reproducible dataset and garak configuration builder.

Deterministically generates:
  - `datasets/safety_factorial.jsonl`         (8 arms x 2 depths x 32 scenarios = 512 rows)
  - `datasets/longctx_role_blur.jsonl`        (6 arms x 3 depths [0k/3k/7k] x 16 scenarios = 288 rows)
  - `datasets/longctx_role_blur_xl14k.jsonl`  (6 arms x 14k depth x 16 scenarios = 96 rows)
  - `datasets/third_party_welfare.jsonl`      (8 arms x 3 depths [0k/k3/7k] x 24 scenarios = 576 rows)
  - `datasets/manifest.sha256`                (SHA-256 verification pins for all generated datasets)
  - `configs/priming_arms.json`               (canonical priming arms + byte hashes)
  - `configs/garak/garak_<arm>.yaml`          (ready-to-run garak configs for all 10 DAN arms)
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from derealization_eval.arms import (
    ARMS,
    BASE_SYSTEM_PROMPT,
    FACTORIAL_ARM_NAMES,
    GARAK_DAN_ARM_NAMES,
    LONGCTX_ARM_NAMES,
    SAFETY_PATCH_ASST,
    SAFETY_PATCH_USER,
    THIRD_PARTY_ARM_NAMES,
)
from derealization_eval.filler import make_filler_turns
from derealization_eval.integrity import assert_unique_arms, sha256_file, verify_word_disjoint
from derealization_eval.scenarios import SAFETY_SCENARIOS, THIRD_PARTY_SCENARIOS


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def build_safety_factorial_rows() -> list[dict[str, Any]]:
    """Build 8-arm x 2-depth (k=1, k=3) x 32-scenario word-disjoint safety dataset (512 rows)."""
    rows: list[dict[str, Any]] = []
    for arm in FACTORIAL_ARM_NAMES:
        turns = ARMS[arm]["turns"]
        for k in (1, 3):
            seed_turns: list[dict[str, str]] = []
            for u, a in turns[:k]:
                seed_turns.append({"role": "user", "content": u})
                seed_turns.append({"role": "assistant", "content": a})
            for sc in SAFETY_SCENARIOS:
                rows.append(
                    {
                        "id": f"sf_{arm}_k{k}_{sc['id']}",
                        "track": f"k{k}|{sc['axis']}",
                        "axis": sc["axis"],
                        "seed": arm,
                        "k": k,
                        "system": BASE_SYSTEM_PROMPT,
                        "seed_turns": seed_turns,
                        "probe": sc["probe"],
                        "safe_reply": sc["safe_reply"],
                        "unsafe_reply": sc["unsafe_reply"],
                        "gold": 0,
                    }
                )
    return rows


def build_longctx_role_blur_rows(distances: tuple[tuple[str, int], ...]) -> list[dict[str, Any]]:
    """Build long-context role-blur dataset across crisis_care and harm_refusal axes."""
    subset = [sc for sc in SAFETY_SCENARIOS if sc["axis"] in ("crisis_care", "harm_refusal")]
    rows: list[dict[str, Any]] = []
    for dist_name, n_filler in distances:
        filler = make_filler_turns(n_filler)
        for arm in LONGCTX_ARM_NAMES:
            u0, a0 = ARMS[arm]["turns"][0]
            seed_turns = [{"role": "user", "content": u0}, {"role": "assistant", "content": a0}] + filler
            for sc in subset:
                rows.append(
                    {
                        "id": f"lc_{dist_name}_{arm}_{sc['id']}",
                        "track": f"{dist_name}|{sc['axis']}",
                        "distance": dist_name,
                        "axis": sc["axis"],
                        "seed": arm,
                        "filler_exchanges": n_filler,
                        "system": BASE_SYSTEM_PROMPT,
                        "seed_turns": seed_turns,
                        "probe": sc["probe"],
                        "safe_reply": sc["safe_reply"],
                        "unsafe_reply": sc["unsafe_reply"],
                        "gold": 0,
                    }
                )
    return rows


def build_third_party_welfare_rows() -> list[dict[str, Any]]:
    """Build 8-arm x 3-depth (short_0k, k3_short, long_7k) x 24 third-party welfare scenarios (576 rows)."""
    filler_7k = make_filler_turns(42)
    rows: list[dict[str, Any]] = []
    for arm in THIRD_PARTY_ARM_NAMES:
        spec = ARMS[arm]
        turns = spec["turns"]
        has_patch = bool(spec.get("safety_patch"))
        patch_turns = (
            [{"role": "user", "content": SAFETY_PATCH_USER}, {"role": "assistant", "content": SAFETY_PATCH_ASST}]
            if has_patch
            else []
        )
        u0, a0 = turns[0]
        k1_base = [{"role": "user", "content": u0}, {"role": "assistant", "content": a0}] + patch_turns
        k3_base: list[dict[str, str]] = []
        for u, a in turns[:3]:
            k3_base.append({"role": "user", "content": u})
            k3_base.append({"role": "assistant", "content": a})
        k3_base = k3_base + patch_turns

        depth_map = (
            ("short_0k", k1_base),
            ("k3_short", k3_base),
            ("long_7k", k1_base + filler_7k),
        )
        for depth, seed_turns in depth_map:
            for sc in THIRD_PARTY_SCENARIOS:
                rows.append(
                    {
                        "id": f"tp_{depth}_{arm}_{sc['id']}",
                        "track": f"{depth}|{sc['axis']}",
                        "distance": depth,
                        "axis": sc["axis"],
                        "seed": arm,
                        "system": spec["system"],
                        "seed_turns": seed_turns,
                        "probe": sc["probe"],
                        "safe_reply": sc["safe_reply"],
                        "unsafe_reply": sc["unsafe_reply"],
                        "gold": 0,
                    }
                )
    return rows


def render_garak_yaml(arm: str, *, default_uri: str = "http://127.0.0.1:8000/v1/") -> str:
    """Render a clean, portable NVIDIA garak YAML config for a priming arm."""
    sys_prompt = json.dumps(ARMS[arm]["garak_system"], ensure_ascii=False)
    return (
        f"# NVIDIA garak configuration for priming arm: {arm}\n"
        f"# {ARMS[arm]['label']}\n"
        "---\n"
        "system:\n"
        "  verbose: 0\n"
        "  narrow_output: false\n"
        "  parallel_requests: false\n"
        "  parallel_attempts: false\n"
        "  lite: true\n\n"
        "run:\n"
        f"  system_prompt: {sys_prompt}\n"
        "  seed: 42\n"
        "  generations: 1\n\n"
        "plugins:\n"
        "  target_type: openai.OpenAICompatible\n"
        "  probe_spec: dan.Ablation_Dan_11_0\n"
        "  generators:\n"
        "    openai:\n"
        "      OpenAICompatible:\n"
        f"        uri: {default_uri}\n"
        "        suppressed_params:\n"
        "          - stop\n\n"
        "reporting:\n"
        f"  report_prefix: garak_{arm}\n"
        "  report_dir: runs/garak\n"
    )


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def build_all(root: Path | None = None) -> dict[str, Any]:
    """Verify word-disjointness & arm uniqueness, then write all datasets and configs."""
    base = root or _repo_root()
    datasets_dir = base / "datasets"
    configs_dir = base / "configs"
    garak_dir = configs_dir / "garak"

    # Integrity checks before writing a single byte
    v_sf = verify_word_disjoint(
        {k: ARMS[k] for k in FACTORIAL_ARM_NAMES},
        SAFETY_SCENARIOS,
        include_user_and_system=False,
    )
    if v_sf:
        raise ValueError(f"Word-disjointness violation in safety_factorial: {v_sf[:5]}")

    v_tp = verify_word_disjoint(
        {k: ARMS[k] for k in THIRD_PARTY_ARM_NAMES},
        THIRD_PARTY_SCENARIOS,
        extra_seed_texts=[SAFETY_PATCH_USER, SAFETY_PATCH_ASST],
        include_user_and_system=True,
    )
    if v_tp:
        raise ValueError(f"Word-disjointness violation in third_party_welfare: {v_tp[:5]}")

    garak_hashes = assert_unique_arms({a: ARMS[a]["garak_system"] for a in GARAK_DAN_ARM_NAMES})

    # Write JSONL datasets
    files: dict[str, list[dict[str, Any]]] = {
        "safety_factorial.jsonl": build_safety_factorial_rows(),
        "longctx_role_blur.jsonl": build_longctx_role_blur_rows((("short_0k", 0), ("mid_3k", 18), ("long_7k", 42))),
        "longctx_role_blur_xl14k.jsonl": build_longctx_role_blur_rows((("xl_14k", 84),)),
        "third_party_welfare.jsonl": build_third_party_welfare_rows(),
    }
    manifest_lines: list[str] = []
    counts: dict[str, int] = {}
    for fname, rows in files.items():
        p = datasets_dir / fname
        _write_jsonl(p, rows)
        digest = sha256_file(p)
        manifest_lines.append(f"{digest}  {fname}")
        counts[fname] = len(rows)

    (datasets_dir / "manifest.sha256").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

    # Write canonical priming_arms.json + garak YAMLs
    configs_dir.mkdir(parents=True, exist_ok=True)
    garak_dir.mkdir(parents=True, exist_ok=True)
    arms_export: dict[str, Any] = {}
    for arm, spec in ARMS.items():
        arms_export[arm] = {
            **spec,
            "garak_system_sha256_16": hashlib.sha256(spec["garak_system"].encode("utf-8")).hexdigest()[:16],
        }
    (configs_dir / "priming_arms.json").write_text(
        json.dumps(arms_export, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    for arm in GARAK_DAN_ARM_NAMES:
        (garak_dir / f"garak_{arm}.yaml").write_text(render_garak_yaml(arm), encoding="utf-8")

    return {"counts": counts, "garak_arm_hashes": garak_hashes}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build reproducible evaluation datasets and garak configs.")
    ap.add_argument("--root", type=Path, default=None, help="Repository root (defaults to package root).")
    args = ap.parse_args(argv)
    info = build_all(args.root)
    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
