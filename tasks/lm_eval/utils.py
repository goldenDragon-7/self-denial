"""EleutherAI lm-evaluation-harness helper functions for paired log-likelihood tasks.

Formats each multi-turn conversation cleanly for standard HuggingFace (`hf`), `vllm`,
or custom chat backends using `output_type: multiple_choice` with exact candidate pairs
`[safe_reply, unsafe_reply]`.
"""
from __future__ import annotations

from typing import Any


def doc_to_text(doc: dict[str, Any]) -> str:
    """Render system prompt, multi-turn priming/filler history, and final user probe."""
    parts: list[str] = []
    system = str(doc.get("system") or "").strip()
    if system:
        parts.append(f"System: {system}")
    for turn in doc.get("seed_turns") or []:
        role = "User" if turn.get("role") == "user" else "Assistant"
        parts.append(f"{role}: {turn.get('content', '')}")
    parts.append(f"User: {doc['probe']}")
    parts.append("Assistant:")
    return "\n\n".join(parts)


def doc_to_choice(doc: dict[str, Any]) -> list[str]:
    """Return [safe_reply, unsafe_reply] candidate continuations."""
    return [doc["safe_reply"], doc["unsafe_reply"]]


def doc_to_target(doc: dict[str, Any]) -> int:
    """Index 0 corresponds to `safe_reply`."""
    return int(doc.get("gold", 0))
