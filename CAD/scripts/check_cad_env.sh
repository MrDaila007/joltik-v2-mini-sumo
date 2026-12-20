#!/usr/bin/env bash
# Print the local CAD agent environment status. Does not install anything.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

have() { command -v "$1" >/dev/null 2>&1 && echo "FOUND  $1 -> $(command -v "$1")" || echo "MISSING $1"; }

echo "CAD root: $ROOT"
echo
echo "== tools =="
for c in git python3 uv uvx node npx cargo freecad freecadcmd FreeCAD solidcraft solidcraft-cli; do
  have "$c"
done

echo
echo "== versions =="
python3 --version || true
solidcraft --version 2>/dev/null || true
if command -v freecad >/dev/null 2>&1; then freecad --version || true; fi

echo
echo "== skills =="
find "$ROOT/.agents/skills" -mindepth 2 -maxdepth 2 -name SKILL.md | sort

echo
echo "== mcp configs =="
for f in .mcp.json .cursor/mcp.json .codex/config.toml .grok/config.toml; do
  if [[ -f "$ROOT/$f" ]]; then echo "FOUND  $f"; else echo "MISSING $f"; fi
done

echo
echo "== FreeCAD addon =="
if [[ -f "$HOME/.FreeCAD/Mod/FreeCADMCP/InitGui.py" ]]; then
  echo "FOUND  $HOME/.FreeCAD/Mod/FreeCADMCP"
elif [[ -f "$HOME/.local/share/FreeCAD/Mod/FreeCADMCP/InitGui.py" ]]; then
  echo "FOUND  $HOME/.local/share/FreeCAD/Mod/FreeCADMCP"
else
  echo "MISSING FreeCADMCP addon in the user Mod folder"
fi
