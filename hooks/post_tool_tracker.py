#!/usr/bin/env python3
"""Antigravity PostToolUse hook: tracks consecutive failures for Two-Strike detection."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import emit_json, load_state, normalize_command, read_stdin_json, save_state, state_file_path


def main() -> int:
    payload = read_stdin_json()
    tool_call = payload.get("toolCall", {})
    cmd = str(tool_call.get("args", {}).get("CommandLine") or "")
    error = payload.get("error")

    if cmd:
        path = state_file_path(payload)
        state = load_state(path)
        norm = normalize_command(cmd)
        strikes = state.setdefault("strikes", {})
        if error:
            strikes[norm] = int(strikes.get(norm, 0)) + 1
            state["last_failed_cmd"] = norm
            state["last_error"] = str(error)[:300]
        else:
            strikes.pop(norm, None)
            if state.get("last_failed_cmd") == norm:
                state["last_failed_cmd"] = ""
                state["last_error"] = ""
        save_state(path, state)

    emit_json({})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
