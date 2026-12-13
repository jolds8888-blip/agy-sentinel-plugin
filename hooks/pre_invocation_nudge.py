#!/usr/bin/env python3
"""Antigravity PreInvocation hook: debounced context-hygiene and Two-Strike reminder."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import emit_json, load_state, read_stdin_json, save_state, state_file_path

STEP_BUCKETS = (80, 140)


def main() -> int:
    payload = read_stdin_json()
    inv_num = int(payload.get("invocationNum", 0))
    steps = int(payload.get("initialNumSteps", 0))

    path = state_file_path(payload)
    state = load_state(path)
    notified = set(state.get("notified_buckets", []))
    messages: list[str] = []

    # 1. Context-bloat threshold alert (idempotent per bucket)
    for bucket in STEP_BUCKETS:
        key = f"steps_{bucket}"
        if steps >= bucket and key not in notified:
            notified.add(key)
            messages.append(
                f"[agy-sentinel] Trajectory reached {steps} steps. "
                "Consider summarizing progress or suggesting /compact before starting a heavy new phase."
            )

    # 2. Two-Strike reminder once at start of follow-up turn if active
    if inv_num == 0:
        active_loops = [cmd for cmd, cnt in state.get("strikes", {}).items() if cnt >= 2]
        if active_loops:
            messages.append(
                "[agy-sentinel] Two-Strike alert active for: "
                + "; ".join(active_loops[:2])
                + ". Propose 2-3 alternative solutions instead of retrying the same command."
            )

    if len(notified) != len(state.get("notified_buckets", [])):
        state["notified_buckets"] = sorted(notified)
        save_state(path, state)

    if not messages:
        emit_json({"injectSteps": [], "terminationBehavior": ""})
        return 0

    emit_json({
        "injectSteps": [
            {"systemMessage": {"systemMessage": "\n".join(messages)}}
        ],
        "terminationBehavior": "",
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
