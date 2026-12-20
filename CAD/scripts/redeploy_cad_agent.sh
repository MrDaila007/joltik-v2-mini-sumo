#!/usr/bin/env bash
# Restore CAD agent links and the FreeCAD addon on a new machine.
# Does not install FreeCAD, SolidCraft, or uv.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

mkdir -p .agents/skills .claude .cursor .codex .grok cad/solidcraft cad/freecad \
  exports/step exports/stl exports/dxf exports/drawings reports scripts

for dest in .claude/skills .cursor/skills .codex/skills; do
  if [[ -L "$dest" || -e "$dest" ]]; then
    rm -rf "$dest"
  fi
  ln -s ../.agents/skills "$dest"
done

if [[ -x scripts/install_freecad_addon.sh ]]; then
  scripts/install_freecad_addon.sh
fi

scripts/check_cad_env.sh
