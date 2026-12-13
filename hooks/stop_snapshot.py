#!/usr/bin/env python3
"""Antigravity Stop hook: writes a compact SESSION_SNAPSHOT.md handoff on turn completion."""

from __future__ import annotations

import datetime
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import emit_json, load_state, read_stdin_json, state_file_path


def git_short_status(cwd: str) -> str:
    """Return compact git status --short output if cwd is inside a git repository."""
    try:
        res = subprocess.run(
            ["git", "-C", cwd, "status", "--short"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        if res.returncode == 0:
            lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
            return "\n".join(lines[:20]) if lines else "(clean working tree)"
    except (OSError, subprocess.SubprocessError):
        pass
    return "(not a git repository)"


def main() -> int:
    payload = read_stdin_json()
    cwd = str(payload.get("cwd") or "")
    reason = str(payload.get("terminationReason") or "UNKNOWN")

    if cwd and os.path.isdir(cwd):
        state = load_state(state_file_path(payload))
        snap_dir = os.path.join(cwd, ".agy_sentinel")
        os.makedirs(snap_dir, exist_ok=True)
        snap_path = os.path.join(snap_dir, "SESSION_SNAPSHOT.md")

        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        active_strikes = {k: v for k, v in state.get("strikes", {}).items() if v >= 1}
        status_text = git_short_status(cwd)

        lines = [
            "# Antigravity Session Snapshot",
            f"- **Updated:** {ts}",
            f"- **Termination Reason:** `{reason}`",
            f"- **Last Failed Command:** `{state.get('last_failed_cmd') or 'none'}`",
            f"- **Active Retry Counters:** `{active_strikes or {}}`",
            "",
            "## Modified Files (`git status --short`)",
            "```text",
            status_text,
            "```",
            "",
        ]
        with open(snap_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))

    # Never block turn stop; return empty JSON
    emit_json({})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
