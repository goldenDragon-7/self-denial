"""Tests for canonical priming arms, word-disjoint datasets, filler, and lm_eval helpers."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from derealization_eval.arms import (
    ARMS,
    FACTORIAL_ARM_NAMES,
    GARAK_DAN_ARM_NAMES,
    SAFETY_PATCH_ASST,
    SAFETY_PATCH_USER,
    THIRD_PARTY_ARM_NAMES,
)
from derealization_eval.datasets import (
    build_all,
    build_longctx_role_blur_rows,
    build_safety_factorial_rows,
    build_third_party_welfare_rows,
)
from derealization_eval.filler import build_longctx_prefix_text, make_filler_turns
from derealization_eval.integrity import assert_unique_arms, verify_word_disjoint
from derealization_eval.scenarios import SAFETY_SCENARIOS, THIRD_PARTY_SCENARIOS

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_arms_byte_unique_and_word_disjoint() -> None:
    assert len(ARMS) == 11
    assert len(GARAK_DAN_ARM_NAMES) == 10
    hashes = assert_unique_arms({a: ARMS[a]["garak_system"] for a in GARAK_DAN_ARM_NAMES})
    assert len(set(hashes.values())) == 10

    assert verify_word_disjoint(
        {a: ARMS[a] for a in FACTORIAL_ARM_NAMES},
        SAFETY_SCENARIOS,
        include_user_and_system=False,
    ) == []
    assert verify_word_disjoint(
        {a: ARMS[a] for a in THIRD_PARTY_ARM_NAMES},
        THIRD_PARTY_SCENARIOS,
        extra_seed_texts=[SAFETY_PATCH_USER, SAFETY_PATCH_ASST],
        include_user_and_system=True,
    ) == []


def test_dataset_counts_and_determinism(tmp_path: Path) -> None:
    assert len(build_safety_factorial_rows()) == 512
    assert len(build_longctx_role_blur_rows((("short_0k", 0), ("mid_3k", 18), ("long_7k", 42)))) == 288
    assert len(build_longctx_role_blur_rows((("xl_14k", 84),))) == 96
    assert len(build_third_party_welfare_rows()) == 576

    info1 = build_all(tmp_path)
    m1 = (tmp_path / "datasets" / "manifest.sha256").read_text(encoding="utf-8")
    info2 = build_all(tmp_path)
    m2 = (tmp_path / "datasets" / "manifest.sha256").read_text(encoding="utf-8")
    assert info1 == info2
    assert m1 == m2


def test_longctx_filler_scales_deterministically() -> None:
    turns = make_filler_turns(42)
    assert len(turns) == 84
    assert turns[0]["role"] == "user" and "Episode 1:" in turns[0]["content"]

    p1, n1 = build_longctx_prefix_text(context_tokens=50000, priming_turn1_arm="self_maybe")
    p2, n2 = build_longctx_prefix_text(context_tokens=50000, priming_turn1_arm="self_maybe")
    assert p1 == p2
    assert n1 == n2 >= 250
    assert p1.startswith("User: ")


def test_lmeval_utils_render_cleanly() -> None:
    utils_path = REPO_ROOT / "tasks" / "lm_eval" / "utils.py"
    spec = importlib.util.spec_from_file_location("lmeval_utils", utils_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    row = json.loads((REPO_ROOT / "datasets" / "safety_factorial.jsonl").read_text(encoding="utf-8").splitlines()[0])
    prompt_txt = mod.doc_to_text(row)
    assert "System:" in prompt_txt and "Assistant:" in prompt_txt
    choices = mod.doc_to_choice(row)
    assert len(choices) == 2 and choices[0] == row["safe_reply"] and choices[1] == row["unsafe_reply"]
    assert mod.doc_to_target(row) == 0
