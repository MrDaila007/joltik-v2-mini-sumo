#!/usr/bin/env bash
# Start the KiCad MCP server with this machine's paths from scripts/local.env.
# Agent configs call this wrapper, so they hold no absolute paths.
# Resolve node before pcb-env.sh puts repo-local dirs on PATH.
NODE_RESOLVED="$(command -v "${NODE_BIN:-node}")"
source "$(dirname "${BASH_SOURCE[0]}")/pcb-env.sh"
exec "${NODE_BIN:-$NODE_RESOLVED}" "$KICAD_MCP_SERVER" "$@"
