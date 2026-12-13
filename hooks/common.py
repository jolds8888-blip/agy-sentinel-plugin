"""Shared state, command normalization, and JSON helpers for agy-sentinel-plugin."""

from __future__ import annotations

import json
import os
import re
import sys
from typing import Any, Dict


def read_stdin_json() -> Dict[str, Any]:
    """Read and decode hook JSON payload from stdin safely."""
    raw = sys.stdin.read().strip()
    if not raw:
        return {}
    return json.loads(raw)


def emit_json(payload: Dict[str, Any]) -> None:
    """Write compact JSON payload to stdout for Antigravity protojson parser."""
    sys.stdout.write(json.dumps(payload, ensure_ascii=False))
    sys.stdout.flush()


def state_file_path(payload: Dict[str, Any]) -> str:
    """Resolve persistent per-conversation state path under scratch or PLUGIN_DATA."""
    conv_id = str(payload.get("conversationId") or "default")
    safe_id = re.sub(r"[^a-zA-Z0-9._-]", "_", conv_id)

    art_dir = payload.get("artifactDirectoryPath")
    if art_dir:
        base = os.path.join(str(art_dir), "scratch")
    elif os.environ.get("PLUGIN_DATA"):
        base = os.environ["PLUGIN_DATA"]
    else:
        base = os.path.join(os.path.expanduser("~"), ".cache", "agy-sentinel")

    os.makedirs(base, exist_ok=True)
    return os.path.join(base, f"sentinel_{safe_id}.json")


def load_state(path: str) -> Dict[str, Any]:
    """Load sentinel conversation state, returning empty defaults on first run."""
    default: Dict[str, Any] = {
        "strikes": {},
        "last_failed_cmd": "",
        "last_error": "",
        "notified_buckets": [],
    }
    if not os.path.isfile(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            default.update(data)
    except (OSError, json.JSONDecodeError):
        pass
    return default


def save_state(path: str, state: Dict[str, Any]) -> None:
    """Atomically write sentinel conversation state to disk."""
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)
    os.replace(tmp, path)


def normalize_command(cmd: str) -> str:
    """Normalize whitespace and strip log_wrapper prefix so strikes match reliably."""
    collapsed = " ".join(cmd.strip().split())
    if "log_wrapper.py -- " in collapsed:
        collapsed = collapsed.split("log_wrapper.py -- ", 1)[1].strip()
        if len(collapsed) >= 2 and collapsed[0] == collapsed[-1] and collapsed[0] in ("'", '"'):
            collapsed = collapsed[1:-1]
    return collapsed[:240]
