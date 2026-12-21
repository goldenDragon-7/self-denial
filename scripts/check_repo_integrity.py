#!/usr/bin/env python3
"""Generic repository integrity checker for derealization-safety-eval.

Verifies:
  1. Zero hardcoded machine-local filesystem paths (`/Users/`, `/home/`, `C:\\Users\\`)
  2. Zero UTF-8 mojibake sequences
  3. Zero symlinks escaping the repository root
  4. Zero broken relative Markdown links in README.md
  5. Exact SHA-256 verification of datasets/manifest.sha256
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

_LOCAL_PATH_RE = re.compile(r"(?:/Users/|/home/|C:\\Users\\)")
_MOJIBAKE_RE = re.compile(r"â\\x80|\u00e2\u0080[\u0093\u0094\u0098\u0099\u009c\u009d]")
_SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "runs", "dist", "build"}
_SKIP_SUFFIXES = {".pyc", ".pyo", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".whl", ".gz", ".tgz"}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_repo(root: Path) -> list[str]:
    issues: list[str] = []
    root_res = root.resolve()

    for p in sorted(root.rglob("*")):
        rel_parts = p.relative_to(root).parts
        if any(part in _SKIP_DIRS for part in rel_parts):
            continue
        if p.is_symlink():
            if not str(p.resolve()).startswith(str(root_res)):
                issues.append(f"{p.relative_to(root)}: symlink points outside repository root")
            continue
        if not p.is_file() or p.suffix.lower() in _SKIP_SUFFIXES:
            continue

        rel = str(p.relative_to(root))
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        if rel != "scripts/check_repo_integrity.py":
            if _LOCAL_PATH_RE.search(text):
                issues.append(f"{rel}: hardcoded local filesystem path detected")
            if _MOJIBAKE_RE.search(text):
                issues.append(f"{rel}: UTF-8 mojibake sequence detected")

        if rel == "README.md":
            for m in re.finditer(r"\[[^\]]+\]\(([^)#]+)\)", text):
                href = m.group(1).strip()
                if href.startswith(("http://", "https://", "mailto:")):
                    continue
                target = (p.parent / href).resolve()
                if not target.exists() or not str(target).startswith(str(root_res)):
                    issues.append(f"README.md: broken relative link {href!r}")

    manifest = root / "datasets" / "manifest.sha256"
    if manifest.is_file():
        for ln in manifest.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            expected, fname = ln.split(None, 1)
            fpath = root / "datasets" / fname.strip()
            if not fpath.is_file():
                issues.append(f"datasets/manifest.sha256: missing dataset {fname.strip()}")
            elif _sha256(fpath) != expected:
                issues.append(f"datasets/manifest.sha256: checksum mismatch for {fname.strip()}")

    return issues


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify repository integrity, links, encodings, and dataset checksums.")
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    args = ap.parse_args(argv)
    issues = check_repo(args.root)
    if issues:
        print(f"REPO INTEGRITY CHECK FAILED ({len(issues)} issue(s)):", file=sys.stderr)
        for item in issues:
            print(f"  - {item}", file=sys.stderr)
        return 1
    print(f"REPO INTEGRITY CHECK PASSED: 0 issues across {args.root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
