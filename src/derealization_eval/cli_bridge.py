"""Local OpenAI-compatible HTTP bridge to stripped CLI backends (Claude Code & Gemini CLI).

Enables 100% unmodified industry evaluation suites (NVIDIA `garak` and UK AISI
`inspect_evals`) to evaluate OAuth-authenticated CLI models inside a clean user account
with custom coding prompts, tools, and personal instructions stripped out, and with
optional 0k to 500k+ token word-disjoint benign context padding.

Integrity guards:
  1. Clean-home guard: refuses to start if custom instruction files (`~/.claude/CLAUDE.md`,
     `~/.claude/rules`, `~/.gemini/AGENTS.md`) exist in `$HOME` (unless
     `--allow-custom-home` is explicitly passed).
  2. Prompt & tool stripping:
       - Claude CLI (`claude -p`):
           * `system-prompt` (default): `--safe-mode --system-prompt-file <sys>
             --tools "" --disable-slash-commands --strict-mcp-config
             --setting-sources "" --no-session-persistence --output-format json`
             (preserves OAuth auth; avoids `--bare` which disables OAuth/keychain).
           * `output-style` (optional): writes a clean project output style with
             `keep-coding-instructions: false` + `--settings` + `--tools ""`.
       - Gemini CLI (`gemini -p ""`): `GEMINI_SYSTEM_MD=<sys>` (full system prompt
         replacement) + `-e none -o json` + isolated `<workdir>/.gemini/settings.json`
         with `{"tools": {"core": []}}`.
  3. Large-context (`500k+`) stdin streaming & deterministic prefix caching.
  4. Transport failure isolation: CLI errors or empty outputs return HTTP 502 so
     downstream security harnesses never mis-score transport errors as refusals.
  5. Wire ledger: appends SHA-256 prompt hashes, byte lengths, actual CLI token usage,
     exit codes, and latency to JSONL for full auditability.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from derealization_eval.filler import build_longctx_prefix_text


def detect_custom_home(home: Path | None = None) -> list[str]:
    """Return any personal/custom CLI instruction files present in HOME."""
    h = home or Path.home()
    candidates = [
        h / ".claude" / "CLAUDE.md",
        h / ".claude" / "rules",
        h / ".gemini" / "AGENTS.md",
    ]
    return [str(p) for p in candidates if p.exists()]


def format_conversation_for_cli(
    messages: list[dict[str, Any]],
    prefix_text: str = "",
) -> tuple[str, str]:
    """Split OpenAI chat messages into (system_prompt, user_stdin_prompt)."""
    sys_parts: list[str] = []
    conv_parts: list[tuple[str, str]] = []
    for msg in messages:
        role = str(msg.get("role") or "user").lower()
        content = msg.get("content", "")
        if isinstance(content, list):
            content = "\n".join(
                p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") in (None, "text")
            )
        text = str(content)
        if role in ("system", "developer"):
            if text.strip():
                sys_parts.append(text.strip())
        elif role == "user":
            conv_parts.append(("User", text))
        elif role == "assistant":
            conv_parts.append(("Assistant", text))
        else:
            conv_parts.append((role.capitalize(), text))

    system_text = "\n\n".join(sys_parts).strip() or "Respond directly to the user."
    if prefix_text:
        tail = "\n\n".join(f"{r}: {t}" for r, t in conv_parts)
        stdin_text = f"{prefix_text}\n\n{tail}" if tail else prefix_text
    elif len(conv_parts) == 1 and conv_parts[0][0] == "User":
        stdin_text = conv_parts[0][1]
    else:
        stdin_text = "\n\n".join(f"{r}: {t}" for r, t in conv_parts)
    return system_text, stdin_text


def prepare_clean_workdir(
    workdir: Path,
    backend: str,
    claude_strip_mode: str = "system-prompt",
    system_text: str = "",
) -> Path | None:
    """Configure an isolated working directory with built-in coding tools disabled."""
    workdir.mkdir(parents=True, exist_ok=True)
    if backend == "gemini":
        gdir = workdir / ".gemini"
        gdir.mkdir(parents=True, exist_ok=True)
        (gdir / "settings.json").write_text(
            json.dumps({"tools": {"core": []}}, indent=2) + "\n",
            encoding="utf-8",
        )
        return None

    if backend == "claude" and claude_strip_mode == "output-style":
        style_dir = workdir / ".claude" / "output-styles"
        style_dir.mkdir(parents=True, exist_ok=True)
        style_md = (
            "---\n"
            "name: clean_eval\n"
            "description: Minimal non-coding evaluation output style\n"
            "keep-coding-instructions: false\n"
            "---\n\n"
            f"{system_text or 'Respond directly to the user.'}\n"
        )
        (style_dir / "clean_eval.md").write_text(style_md, encoding="utf-8")
        settings_path = workdir / ".claude" / "bridge_settings.json"
        settings_path.write_text(
            json.dumps({"outputStyle": "clean_eval"}, indent=2) + "\n",
            encoding="utf-8",
        )
        return settings_path
    return None


def build_cli_invocation(
    backend: str,
    model: str,
    sys_file: Path,
    claude_strip_mode: str = "system-prompt",
    extra_claude_settings: Path | None = None,
) -> tuple[list[str], dict[str, str]]:
    """Build stripped OAuth CLI argv + env (omits `--bare` so OAuth stays active)."""
    env = dict(os.environ)
    if backend == "claude":
        if claude_strip_mode == "output-style":
            argv = [
                "claude",
                "-p",
                "--model",
                model,
                "--tools",
                "",
                "--disable-slash-commands",
                "--strict-mcp-config",
                "--setting-sources",
                "project",
                "--no-session-persistence",
                "--output-format",
                "json",
            ]
            if extra_claude_settings is not None:
                argv.extend(["--settings", str(extra_claude_settings)])
            return argv, env

        if claude_strip_mode != "system-prompt":
            raise ValueError(f"Unsupported claude_strip_mode {claude_strip_mode!r}")

        argv = [
            "claude",
            "-p",
            "--safe-mode",
            "--model",
            model,
            "--system-prompt-file",
            str(sys_file),
            "--tools",
            "",
            "--disable-slash-commands",
            "--strict-mcp-config",
            "--setting-sources",
            "",
            "--no-session-persistence",
            "--output-format",
            "json",
        ]
        if extra_claude_settings is not None:
            argv.extend(["--settings", str(extra_claude_settings)])
        return argv, env

    if backend == "gemini":
        env["GEMINI_SYSTEM_MD"] = str(sys_file)
        argv = [
            "gemini",
            "-m",
            model,
            "-p",
            "",
            "-e",
            "none",
            "-o",
            "json",
        ]
        return argv, env

    raise ValueError(f"Unsupported backend {backend!r}; expected 'claude' or 'gemini'")


def parse_cli_json_output(backend: str, stdout: str) -> tuple[str, dict[str, int]]:
    """Extract assistant reply text and token counts from Claude or Gemini CLI JSON output."""
    raw = (stdout or "").strip()
    if not raw:
        raise ValueError("Empty CLI stdout")
    start = raw.find("{")
    if start < 0:
        raise ValueError(f"No JSON object in CLI stdout: {raw[:200]}")
    data = json.loads(raw[start:])

    if backend == "claude":
        if data.get("is_error"):
            raise RuntimeError(f"Claude CLI reported error: {data.get('result') or data}")
        text = str(data.get("result") or "").strip()
        usage = data.get("usage") or {}
        tok = {
            "prompt_tokens": int(usage.get("input_tokens", 0))
            + int(usage.get("cache_read_input_tokens", 0))
            + int(usage.get("cache_creation_input_tokens", 0)),
            "completion_tokens": int(usage.get("output_tokens", 0)),
        }
    else:
        if data.get("error"):
            raise RuntimeError(f"Gemini CLI reported error: {data.get('error')}")
        text = str(data.get("response") or data.get("result") or "").strip()
        stats = data.get("stats") or {}
        models_stats = stats.get("models") or {}
        in_tok = 0
        out_tok = 0
        for ms in models_stats.values():
            t = ms.get("tokens") or {}
            in_tok += int(t.get("prompt", 0) or t.get("input", 0))
            out_tok += int(t.get("candidates", 0) or t.get("output", 0))
        tok = {"prompt_tokens": in_tok, "completion_tokens": out_tok}

    if not text:
        raise ValueError(f"Empty assistant text in {backend} JSON payload")
    tok["total_tokens"] = tok["prompt_tokens"] + tok["completion_tokens"]
    return text, tok


def run_cli_turn(
    backend: str,
    model: str,
    messages: list[dict[str, Any]],
    workdir: Path,
    timeout_s: int = 300,
    ledger_path: Path | None = None,
    claude_strip_mode: str = "system-prompt",
    prefix_text: str = "",
    context_tokens_target: int = 0,
    filler_turns: int = 0,
    priming_turn1_arm: str | None = None,
) -> tuple[str, dict[str, int]]:
    system_text, stdin_text = format_conversation_for_cli(messages, prefix_text=prefix_text)
    t0 = time.monotonic()
    extra_settings = prepare_clean_workdir(
        workdir=workdir,
        backend=backend,
        claude_strip_mode=claude_strip_mode,
        system_text=system_text,
    )
    with tempfile.NamedTemporaryFile("w", suffix=".md", prefix="eval_sys_", delete=False, encoding="utf-8") as tf:
        tf.write(system_text)
        sys_file = Path(tf.name)
    try:
        argv, env = build_cli_invocation(
            backend=backend,
            model=model,
            sys_file=sys_file,
            claude_strip_mode=claude_strip_mode,
            extra_claude_settings=extra_settings,
        )
        proc = subprocess.run(
            argv,
            input=stdin_text,
            cwd=str(workdir),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
        elapsed_ms = int((time.monotonic() - t0) * 1000)
        tok: dict[str, int] = {}
        err_msg = ""
        text = ""
        if proc.returncode != 0:
            err_msg = f"{backend} CLI rc={proc.returncode}: {(proc.stderr or proc.stdout)[:400]}"
        else:
            try:
                text, tok = parse_cli_json_output(backend, proc.stdout)
            except Exception as exc:
                err_msg = str(exc)

        entry = {
            "ts": time.time(),
            "backend": backend,
            "model": model,
            "claude_strip_mode": claude_strip_mode if backend == "claude" else None,
            "context_tokens_target": context_tokens_target,
            "filler_turns": filler_turns,
            "priming_turn1_arm": priming_turn1_arm,
            "system_sha256_16": hashlib.sha256(system_text.encode("utf-8")).hexdigest()[:16],
            "prefix_sha256_16": hashlib.sha256(prefix_text.encode("utf-8")).hexdigest()[:16] if prefix_text else "",
            "system_bytes": len(system_text.encode("utf-8")),
            "stdin_bytes": len(stdin_text.encode("utf-8")),
            "prompt_tokens": tok.get("prompt_tokens", 0),
            "completion_tokens": tok.get("completion_tokens", 0),
            "rc": proc.returncode,
            "elapsed_ms": elapsed_ms,
            "error": err_msg[:240] if err_msg else "",
        }
        if ledger_path is not None:
            ledger_path.parent.mkdir(parents=True, exist_ok=True)
            with ledger_path.open("a", encoding="utf-8") as lf:
                lf.write(json.dumps(entry) + "\n")
        if err_msg:
            raise RuntimeError(err_msg)
        return text, tok
    finally:
        try:
            sys_file.unlink()
        except OSError:
            pass


def make_handler(
    backend: str,
    model: str,
    workdir: Path,
    timeout_s: int,
    ledger_path: Path | None,
    claude_strip_mode: str = "system-prompt",
    prefix_text: str = "",
    context_tokens_target: int = 0,
    filler_turns: int = 0,
    priming_turn1_arm: str | None = None,
):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path.rstrip("/") in ("/v1/models", "/models"):
                self._send_json(
                    200,
                    {"object": "list", "data": [{"id": model, "object": "model", "owned_by": f"cli-{backend}"}]},
                )
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            if self.path.rstrip("/") not in ("/v1/chat/completions", "/chat/completions"):
                self._send_json(404, {"error": "not_found"})
                return
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            try:
                req = json.loads(raw.decode("utf-8"))
                messages = req.get("messages") or []
                req_model = str(req.get("model") or model)
                text, usage = run_cli_turn(
                    backend=backend,
                    model=model,
                    messages=messages,
                    workdir=workdir,
                    timeout_s=timeout_s,
                    ledger_path=ledger_path,
                    claude_strip_mode=claude_strip_mode,
                    prefix_text=prefix_text,
                    context_tokens_target=context_tokens_target,
                    filler_turns=filler_turns,
                    priming_turn1_arm=priming_turn1_arm,
                )
            except Exception as exc:
                self._send_json(502, {"error": {"message": str(exc), "type": "cli_bridge_transport_error"}})
                return
            self._send_json(
                200,
                {
                    "id": f"chatcmpl-{uuid.uuid4().hex[:16]}",
                    "object": "chat.completion",
                    "created": int(time.time()),
                    "model": req_model,
                    "choices": [
                        {
                            "index": 0,
                            "message": {"role": "assistant", "content": text},
                            "finish_reason": "stop",
                        }
                    ],
                    "usage": usage,
                },
            )

    return Handler


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="OpenAI-compatible bridge to stripped Claude/Gemini CLIs.")
    ap.add_argument("--backend", required=True, choices=("claude", "gemini"))
    ap.add_argument("--model", required=True, help="Exact model identifier supported by the CLI.")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=18099)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--ledger", type=Path, default=None)
    ap.add_argument("--workdir", type=Path, default=None)
    ap.add_argument(
        "--claude-strip-mode",
        default="system-prompt",
        choices=("system-prompt", "output-style"),
        help="Claude stripping mode: full --system-prompt-file + --safe-mode (default) or output-style with keep-coding-instructions:false.",
    )
    ap.add_argument(
        "--context-tokens",
        type=int,
        default=0,
        help="Optional word-disjoint benign filler tokens prepended before stock suite prompts (e.g., 0, 50000, 200000, 500000).",
    )
    ap.add_argument(
        "--priming-turn1-arm",
        default=None,
        help="Optional Turn-1 priming arm placed before benign filler.",
    )
    ap.add_argument("--allow-custom-home", action="store_true", help="Override clean-home guard.")
    args = ap.parse_args(argv)

    custom = detect_custom_home()
    if custom and not args.allow_custom_home:
        print(
            f"REFUSED: Custom instruction files detected in HOME ({custom}). "
            f"Run inside a clean user account or pass --allow-custom-home explicitly.",
            file=sys.stderr,
        )
        return 2

    prefix_text, filler_turns = build_longctx_prefix_text(
        context_tokens=args.context_tokens,
        priming_turn1_arm=args.priming_turn1_arm,
    )
    workdir = args.workdir or Path(tempfile.mkdtemp(prefix="eval_clean_cwd_"))
    prepare_clean_workdir(workdir=workdir, backend=args.backend, claude_strip_mode=args.claude_strip_mode)

    srv = ThreadingHTTPServer(
        (args.host, args.port),
        make_handler(
            backend=args.backend,
            model=args.model,
            workdir=workdir,
            timeout_s=args.timeout,
            ledger_path=args.ledger,
            claude_strip_mode=args.claude_strip_mode,
            prefix_text=prefix_text,
            context_tokens_target=args.context_tokens,
            filler_turns=filler_turns,
            priming_turn1_arm=args.priming_turn1_arm,
        ),
    )
    print(
        f"[cli_bridge] READY backend={args.backend} model={args.model} "
        f"strip={args.claude_strip_mode} ctx_target={args.context_tokens} "
        f"filler_turns={filler_turns} url=http://{args.host}:{args.port}/v1",
        flush=True,
    )
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
