# Source this file before PCB tools:
#   source PCB/scripts/pcb-env.sh

PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PCB_ROOT
# Per-machine overrides (git-ignored); template: local.env.example
[[ -f "$PCB_ROOT/scripts/local.env" ]] && source "$PCB_ROOT/scripts/local.env"
export PATH="$PCB_ROOT/tools/bin:$PCB_ROOT/.venv/bin:$PATH"
kicad_flatpak_lib() {
  local current="$1" runtime="$2" suffix="$3"
  if [[ -d "$current" ]]; then
    printf '%s\n' "$current"
    return 0
  fi
  local base hit
  for base in /var/lib/flatpak/runtime "${HOME}/.local/share/flatpak/runtime"; do
    hit="$(find "$base/$runtime" -maxdepth 5 -type d -path "*/files/$suffix" 2>/dev/null | sort | tail -n 1)"
    if [[ -n "$hit" && -d "$hit" ]]; then
      printf '%s\n' "$hit"
      return 0
    fi
  done
  printf '%s\n' "$current"
}

export KICAD_SYMBOL_DIR="$(kicad_flatpak_lib "${KICAD_SYMBOL_DIR:-/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Symbols/x86_64/stable/5efd3530156c3956dc77edb7eae96d17af84a272e6e510235ad3a35ef8f3773e/files/symbols}" org.kicad.KiCad.Library.Symbols symbols)"
export KICAD_FOOTPRINT_DIR="$(kicad_flatpak_lib "${KICAD_FOOTPRINT_DIR:-/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Footprints/x86_64/stable/509ce02779376f890c797027cf50bad4776e4a4d3c9df70ebc807f7a762e537c/files/footprints}" org.kicad.KiCad.Library.Footprints footprints)"
export KICAD_3DMODEL_DIR="$(kicad_flatpak_lib "${KICAD_3DMODEL_DIR:-/var/lib/flatpak/runtime/org.kicad.KiCad.Library.Packages3D/x86_64/stable/d3371f2dc21d93119e888c531bb9f1048bb026a07a5df28061017e3a7d715a7d/files/3dmodels}" org.kicad.KiCad.Library.Packages3D 3dmodels)"
unset -f kicad_flatpak_lib
export KICAD10_SYMBOL_DIR="${KICAD10_SYMBOL_DIR:-$KICAD_SYMBOL_DIR}"
export KICAD10_FOOTPRINT_DIR="${KICAD10_FOOTPRINT_DIR:-$KICAD_FOOTPRINT_DIR}"
export KICAD10_3DMODEL_DIR="${KICAD10_3DMODEL_DIR:-$KICAD_3DMODEL_DIR}"
# SKiDL still probes older versioned variables.
for _ver in 6 7 8 9; do
  eval "export KICAD${_ver}_SYMBOL_DIR=\"\${KICAD${_ver}_SYMBOL_DIR:-\$KICAD_SYMBOL_DIR}\""
  eval "export KICAD${_ver}_FOOTPRINT_DIR=\"\${KICAD${_ver}_FOOTPRINT_DIR:-\$KICAD_FOOTPRINT_DIR}\""
done
unset _ver
export KICAD_MCP_DIR="${KICAD_MCP_DIR:-$HOME/KiCAD-MCP-Server}"
export KICAD_MCP_SERVER="${KICAD_MCP_SERVER:-$KICAD_MCP_DIR/dist/index.js}"
export KICAD_PYTHON="${KICAD_PYTHON:-$KICAD_MCP_DIR/.venv/bin/python}"
export FREEROUTING_JAR="${FREEROUTING_JAR:-$PCB_ROOT/tools/freerouting/freerouting-2.0.1.jar}"
export FREEROUTING_JAVA="${FREEROUTING_JAVA:-$PCB_ROOT/tools/jre21/bin/java}"  # Freerouting 2.0.1 needs Java 21
export PYTHONPATH="$PCB_ROOT/tools/py314-site:$PCB_ROOT/.venv/lib/python3.12/site-packages${PYTHONPATH:+:$PYTHONPATH}"
