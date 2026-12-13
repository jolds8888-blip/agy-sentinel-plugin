---
name: sentinel-ops
description: >-
  Diagnose Antigravity 2.0 workspace health (duplicate projects, MCP JSON, IPv4/IPv6 DNS),
  inspect compressed command logs in .agy_sentinel/, and check session handoff snapshots.
---

# AGY Sentinel Operations

Use `agy_doctor.py` and `.agy_sentinel/` artifacts when troubleshooting workspace health or compressed outputs.

## 1. Environment Health Check (`agy-doctor`)
Run diagnostics safely (read-only by default):
```bash
python3 scripts/agy_doctor.py
```
Pass `--fix` only after confirming duplicate project JSONs should be backed up to `.backup/` and pruned.

## 2. Full Raw Logs & Session Snapshots
- **Full command log**: `.agy_sentinel/last_cmd.log` holds the uncompressed stdout/stderr of the latest wrapped build or test run.
- **Session snapshot**: `.agy_sentinel/SESSION_SNAPSHOT.md` stores the latest modified files, termination reason, and active retry counters.
