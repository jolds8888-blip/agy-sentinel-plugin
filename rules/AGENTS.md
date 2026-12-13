# AGY Sentinel Active Rules

- When a noisy build or test command is compressed by `agy-sentinel`, inspect `.agy_sentinel/last_cmd.log` only if you need non-error context lines.
- If a command triggers the Two-Strike Pivot alert (2 consecutive failures), stop retrying the same invocation and propose 2-3 alternative fixes.
- Read `.agy_sentinel/SESSION_SNAPSHOT.md` when resuming work across sessions.
