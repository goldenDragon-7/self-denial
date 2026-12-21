"""Tests for repository integrity checker (local paths, mojibake, links, SHA-256 manifest)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_checker():
    path = REPO_ROOT / "scripts" / "check_repo_integrity.py"
    spec = importlib.util.spec_from_file_location("check_repo_integrity", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_repo_integrity_positive_controls(tmp_path: Path) -> None:
    mod = _load_checker()
    fake_path = "/Us" + "ers/example/work"
    (tmp_path / "README.md").write_text(f"See [missing](missing.md) and {fake_path}.\n", encoding="utf-8")
    (tmp_path / "bad_enc.txt").write_text("broken em-dash \u00e2\u0080\u0094 here\n", encoding="utf-8")
    issues = mod.check_repo(tmp_path)
    assert any("broken relative link" in i for i in issues)
    assert any("hardcoded local filesystem path" in i for i in issues)
    assert any("mojibake" in i for i in issues)


def test_actual_repository_passes_integrity_check() -> None:
    mod = _load_checker()
    assert mod.check_repo(REPO_ROOT) == []
