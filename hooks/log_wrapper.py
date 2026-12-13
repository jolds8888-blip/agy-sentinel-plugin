#!/usr/bin/env python3
"""Compress noisy CLI output while saving the full raw log to .agy_sentinel/last_cmd.log.

Preserves exact process exit codes and never truncates error/traceback lines.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

MAX_PASSTHROUGH_LINES = 55
HEAD_LINES = 12
TAIL_LINES = 18
MAX_ERROR_LINES = 25

ERROR_LINE_RE = re.compile(
    r"(error|exception|traceback|failed|fatal|panic|errno|assertionerror|syntaxerror|modulenotfounderror)",
    re.IGNORECASE,
)


def compress_lines(lines: list[str], log_path: str) -> list[str]:
    """Keep all key diagnostic lines while compacting noisy middle output."""
    if len(lines) <= MAX_PASSTHROUGH_LINES:
        return lines

    head = lines[:HEAD_LINES]
    tail = lines[-TAIL_LINES:]
    middle = lines[HEAD_LINES:-TAIL_LINES]

    error_hits = [ln for ln in middle if ERROR_LINE_RE.search(ln)][:MAX_ERROR_LINES]
    omitted = max(0, len(middle) - len(error_hits))

    out = list(head)
    out.append(f"\n[agy-sentinel] ... compressed {omitted} noisy lines (full log: {log_path}) ...\n")
    if error_hits:
        out.append("[agy-sentinel] Key diagnostic lines from middle:\n")
        out.extend(error_hits)
        out.append("[agy-sentinel] --- tail ---\n")
    out.extend(tail)
    return out


def main() -> int:
    if "--" in sys.argv:
        idx = sys.argv.index("--")
        cmd_parts = sys.argv[idx + 1 :]
    else:
        cmd_parts = sys.argv[1:]

    if not cmd_parts:
        print("[agy-sentinel] No command supplied to log_wrapper.py", file=sys.stderr)
        return 2

    cmd_str = cmd_parts[0] if len(cmd_parts) == 1 else " ".join(cmd_parts)
    log_dir = os.path.join(os.getcwd(), ".agy_sentinel")
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "last_cmd.log")

    proc = subprocess.run(
        cmd_str,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
    )
    lines = proc.stdout.splitlines(keepends=True)
    with open(log_path, "w", encoding="utf-8") as fh:
        fh.writelines(lines)

    for ln in compress_lines(lines, ".agy_sentinel/last_cmd.log"):
        sys.stdout.write(ln)
    sys.stdout.flush()
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
