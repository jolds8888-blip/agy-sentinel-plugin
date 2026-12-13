#!/usr/bin/env python3
"""Antigravity 2.0 environment diagnostics and cleanup utility (agy-doctor).

Checks duplicate project metadata, JSON configs (mcp_config.json / hooks.json),
IPv4 vs IPv6 DNS resolution, and stale scratch artifacts.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import socket
import sys
from collections import defaultdict
from typing import Any, Dict, List


def check_json_file(path: str) -> str:
    """Validate a JSON config file and return an OK or ERROR status string."""
    if not os.path.isfile(path):
        return f"MISSING ({path})"
    try:
        with open(path, "r", encoding="utf-8") as fh:
            json.load(fh)
        return "OK"
    except (OSError, json.JSONDecodeError) as exc:
        return f"INVALID JSON ({exc})"


def scan_duplicate_projects(projects_dir: str, fix: bool = False) -> Dict[str, Any]:
    """Detect duplicate workspace/project entries under ~/.gemini/config/projects/."""
    report: Dict[str, Any] = {
        "projects_dir": projects_dir,
        "total_files": 0,
        "duplicate_groups": [],
        "dead_paths": [],
        "removed": [],
    }
    if not os.path.isdir(projects_dir):
        return report

    files = sorted(glob.glob(os.path.join(projects_dir, "*.json")))
    report["total_files"] = len(files)
    by_workspace: Dict[str, List[str]] = defaultdict(list)

    for fp in files:
        try:
            with open(fp, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, json.JSONDecodeError):
            continue
        ws_key = str(
            data.get("workspacePath")
            or data.get("rootPath")
            or data.get("path")
            or data.get("name")
            or ""
        ).strip()
        if ws_key:
            by_workspace[ws_key].append(fp)
            if ws_key.startswith("/") and not os.path.exists(ws_key):
                report["dead_paths"].append({"file": fp, "path": ws_key})

    for ws, group in by_workspace.items():
        if len(group) <= 1:
            continue
        # Keep newest modified entry; optionally back up and prune older duplicates
        ordered = sorted(group, key=lambda p: os.path.getmtime(p), reverse=True)
        keep = ordered[0]
        dups = ordered[1:]
        report["duplicate_groups"].append({"workspace": ws, "keep": keep, "duplicates": dups})
        if fix:
            backup_dir = os.path.join(projects_dir, ".backup")
            os.makedirs(backup_dir, exist_ok=True)
            for dup in dups:
                shutil.copy2(dup, os.path.join(backup_dir, os.path.basename(dup)))
                os.remove(dup)
                report["removed"].append(dup)

    return report


def check_dns_families(hosts: tuple[str, ...] = ("github.com", "generativelanguage.googleapis.com")) -> List[Dict[str, Any]]:
    """Probe IPv4 vs IPv6 DNS resolution to detect AAAA-only hang risks."""
    results = []
    for host in hosts:
        has_v4 = False
        has_v6 = False
        try:
            infos = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
            has_v4 = any(i[0] == socket.AF_INET for i in infos)
            has_v6 = any(i[0] == socket.AF_INET6 for i in infos)
        except OSError:
            pass
        results.append({"host": host, "ipv4": has_v4, "ipv6": has_v6})
    return results


def dir_size_mb(path: str) -> float:
    """Return recursive directory size in megabytes."""
    if not os.path.isdir(path):
        return 0.0
    total = 0
    for root, _, files in os.walk(path):
        for fn in files:
            try:
                total += os.path.getsize(os.path.join(root, fn))
            except OSError:
                pass
    return round(total / (1024 * 1024), 2)


def main() -> int:
    parser = argparse.ArgumentParser(description="Antigravity 2.0 environment health diagnostics")
    parser.add_argument("--gemini-dir", default=os.path.expanduser("~/.gemini"))
    parser.add_argument("--fix", action="store_true", help="Safely back up and prune duplicate project JSONs")
    parser.add_argument("--skip-network", action="store_true", help="Skip DNS family checks")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args()

    projects_dir = os.path.join(args.gemini_dir, "config", "projects")
    mcp_cfg = os.path.join(args.gemini_dir, "antigravity", "mcp_config.json")
    scratch_dir = os.path.join(args.gemini_dir, "antigravity", "scratch")
    plugin_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    summary = {
        "configs": {
            "mcp_config": check_json_file(mcp_cfg),
            "plugin_manifest": check_json_file(os.path.join(plugin_root, "plugin.json")),
            "hooks_config": check_json_file(os.path.join(plugin_root, "hooks.json")),
        },
        "projects": scan_duplicate_projects(projects_dir, fix=args.fix),
        "scratch_size_mb": dir_size_mb(scratch_dir),
        "dns": [] if args.skip_network else check_dns_families(),
    }

    if args.json:
        print(json.dumps(summary, indent=2))
        return 0

    print("=== agy-doctor Diagnostics ===")
    print("Configs:")
    for k, v in summary["configs"].items():
        print(f"  - {k}: {v}")

    proj = summary["projects"]
    print(f"Projects ({proj['total_files']} JSON files):")
    print(f"  - Duplicate groups: {len(proj['duplicate_groups'])}")
    print(f"  - Dead paths: {len(proj['dead_paths'])}")
    if proj["removed"]:
        print(f"  - Pruned duplicates (backed up in .backup/): {len(proj['removed'])}")
    print(f"Scratch cache size: {summary['scratch_size_mb']} MB")

    if summary["dns"]:
        print("DNS Resolution:")
        for row in summary["dns"]:
            print(f"  - {row['host']}: IPv4={row['ipv4']} | IPv6={row['ipv6']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
