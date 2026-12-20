#!/usr/bin/env bash
# Install the neka-nat FreeCADMCP addon into the current user's FreeCAD Mod folder.
# Does not install FreeCAD or uv. Safe to re-run.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/vendor/FreeCADMCP"

if [[ ! -f "$SRC/InitGui.py" ]]; then
  echo "Addon source missing: $SRC/InitGui.py" >&2
  exit 1
fi

resolve_mod_dir() {
  local cmd
  for cmd in freecadcmd FreeCADCmd freecad FreeCAD; do
    if command -v "$cmd" >/dev/null 2>&1; then
      "$cmd" -c 'import FreeCAD, os; print(os.path.join(FreeCAD.getUserAppDataDir(), "Mod"))' 2>/dev/null | tail -n 1
      return 0
    fi
  done
  return 1
}

MOD_DIR=""
if MOD_DIR="$(resolve_mod_dir)"; then
  :
else
  # Ubuntu default from neka-nat/freecad-mcp docs. Used until FreeCAD is installed.
  MOD_DIR="${HOME}/.FreeCAD/Mod"
  echo "FreeCAD is not on PATH. Copying the addon to the Ubuntu default: $MOD_DIR"
fi

mkdir -p "$MOD_DIR"
rm -rf "$MOD_DIR/FreeCADMCP"
cp -a "$SRC" "$MOD_DIR/FreeCADMCP"

if [[ ! -f "$MOD_DIR/FreeCADMCP/InitGui.py" ]]; then
  echo "Install failed: $MOD_DIR/FreeCADMCP/InitGui.py is missing" >&2
  exit 1
fi

echo "Installed FreeCADMCP to $MOD_DIR/FreeCADMCP"
echo "Next: start FreeCAD, select workbench MCP Addon, click Start RPC Server."
echo "RPC default: 127.0.0.1:9875"
