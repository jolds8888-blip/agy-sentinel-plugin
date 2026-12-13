#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_GLOBAL="$HOME/.gemini/config/plugins/agy-sentinel-plugin"
TARGET_LOCAL=".agents/plugins/agy-sentinel-plugin"

usage() {
  cat <<EOF
Usage: ./scripts/install.sh [--global | --workspace]

Installs agy-sentinel-plugin via symlink:
  --global     Install into ~/.gemini/config/plugins/agy-sentinel-plugin (default)
  --workspace  Install into ./.agents/plugins/agy-sentinel-plugin
EOF
}

MODE="${1:---global}"
case "$MODE" in
  --global)
    mkdir -p "$(dirname "$TARGET_GLOBAL")"
    ln -sfn "$REPO_DIR" "$TARGET_GLOBAL"
    echo "Installed agy-sentinel-plugin -> $TARGET_GLOBAL"
    ;;
  --workspace)
    mkdir -p "$(dirname "$TARGET_LOCAL")"
    ln -sfn "$REPO_DIR" "$TARGET_LOCAL"
    echo "Installed agy-sentinel-plugin -> $TARGET_LOCAL"
    ;;
  -h|--help)
    usage
    exit 0
    ;;
  *)
    echo "Unknown option: $MODE" >&2
    usage
    exit 1
    ;;
esac
