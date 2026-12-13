#!/usr/bin/env python3
"""Antigravity PreToolUse hook: safety gate, Two-Strike loop breaker, and log compression."""

from __future__ import annotations

import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import emit_json, load_state, normalize_command, read_stdin_json, state_file_path

# Hard-deny patterns that should never run automatically
DANGEROUS_PATTERNS = (
    (re.compile(r"\brm\s+-[a-zA-Z]*(?:rf|fr)[a-zA-Z]*\s+(?:/|~|\$HOME|\*)(?:[\s/*]|$)"), "Blocked destructive recursive deletion of root/home."),
    (re.compile(r":\(\)\s*\{\s*:\|:\s*&\s*\}\s*;"), "Blocked fork-bomb shell pattern."),
    (re.compile(r"\b(mkfs|dd\s+if=/dev/zero|wipefs)\b"), "Blocked low-level disk wipe command."),
    (re.compile(r"\bcurl\b[^|]*\|\s*(ba)?sh\b"), "Blocked piping remote script directly into shell."),
    (re.compile(r"\bgit\s+push\b[^\n]*(--force|-f)\b"), "Blocked force-push to remote git branch."),
    (re.compile(r"\b(cat|echo|printf|head|tail|printenv)\b[^\n]*\.env\b"), "Blocked printing .env secrets into LLM context."),
)

# Simple single-command dev tools safe to wrap with stdout compression
COMPRESSIBLE_PREFIXES = (
    "pytest",
    "python3 -m pytest",
    "python3 -m unittest",
    "python -m unittest",
    "npm test",
    "npm run build",
    "npm ci",
    "pip install",
    "python3 -m pip install",
    "cargo test",
    "cargo build",
    "docker build",
)

SHELL_META_RE = re.compile(r"[;&|`$><]")


def evaluate_command(cmd: str, state: dict) -> dict:
    """Evaluate a shell command against security, Two-Strike, and log-compression rules."""
    stripped = cmd.strip()
    for pat, msg in DANGEROUS_PATTERNS:
        if pat.search(stripped):
            return {"decision": "deny", "reason": f"[agy-sentinel] {msg}"}

    norm = normalize_command(stripped)
    strikes = int(state.get("strikes", {}).get(norm, 0))
    if strikes >= 2:
        return {
            "decision": "ask",
            "reason": (
                f"[agy-sentinel] Two-Strike Pivot triggered: '{norm}' already failed {strikes} times. "
                "Stop repeating the same command and choose an alternative approach."
            ),
        }

    compress_enabled = os.environ.get("AGY_SENTINEL_COMPRESS", "1") != "0"
    if (
        compress_enabled
        and not SHELL_META_RE.search(stripped)
        and "log_wrapper.py" not in stripped
        and any(stripped == p or stripped.startswith(p + " ") for p in COMPRESSIBLE_PREFIXES)
    ):
        wrapper = os.path.join(os.path.dirname(os.path.abspath(__file__)), "log_wrapper.py")
        wrapped = f"python3 {shlex.quote(wrapper)} -- {shlex.quote(stripped)}"
        return {
            "decision": "allow",
            "reason": "[agy-sentinel] Wrapped noisy build/test command with output compressor.",
            "overwrite": {"CommandLine": wrapped},
        }

    if os.environ.get("AGY_SENTINEL_STRICT") == "1":
        return {"decision": "ask", "reason": "[agy-sentinel] Strict mode: confirm command execution."}

    return {"decision": "allow"}


def main() -> int:
    payload = read_stdin_json()
    tool_call = payload.get("toolCall", {})
    args = tool_call.get("args", {})
    cmd = str(args.get("CommandLine") or "")
    if not cmd:
        emit_json({"decision": "allow"})
        return 0

    state = load_state(state_file_path(payload))
    emit_json(evaluate_command(cmd, state))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
