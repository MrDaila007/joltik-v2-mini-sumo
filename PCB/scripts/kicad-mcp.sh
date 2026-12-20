#!/usr/bin/env bash
# Start the KiCad MCP server with this machine's paths from scripts/local.env.
# Agent configs call this wrapper, so they hold no absolute paths.
source "$(dirname "${BASH_SOURCE[0]}")/pcb-env.sh"
exec "${NODE_BIN:-node}" "$KICAD_MCP_SERVER" "$@"
