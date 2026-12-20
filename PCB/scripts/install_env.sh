#!/usr/bin/env bash
# Recreate the local PCB toolchain. Does not use sudo and does not install paid services.
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PCB_ROOT"
[[ -f scripts/local.env ]] && source scripts/local.env

need() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "missing required command: $1" >&2
    exit 1
  }
}

need python3
need node
need java
need git
need flatpak
need curl

if ! flatpak info org.kicad.KiCad >/dev/null 2>&1; then
  echo "KiCad Flatpak org.kicad.KiCad is not installed. Install it with:" >&2
  echo "  flatpak install flathub org.kicad.KiCad" >&2
  echo "This step needs network and may need admin rights for a system Flatpak." >&2
  exit 1
fi

if [[ ! -x "$PCB_ROOT/.venv/bin/python" ]]; then
  python3 -m venv "$PCB_ROOT/.venv"
fi
"$PCB_ROOT/.venv/bin/pip" install --upgrade pip
"$PCB_ROOT/.venv/bin/pip" install -r "$PCB_ROOT/requirements.txt"

mkdir -p "$PCB_ROOT/tools/py314-site"
flatpak run --command=python3 org.kicad.KiCad -m pip install --upgrade \
  --target "$PCB_ROOT/tools/py314-site" 'numpy' 'shapely>=2.0.3'

"$PCB_ROOT/scripts/install_skills.sh"
python3 "$PCB_ROOT/scripts/write_agents.py"

if [[ ! -x "$PCB_ROOT/tools/ngspice/usr/bin/ngspice" ]]; then
  echo "ngspice is not extracted under tools/ngspice." >&2
  echo "System install needs sudo: sudo apt-get install ngspice" >&2
  echo "Or download the Ubuntu package and extract it:" >&2
  echo "  apt-get download ngspice" >&2
  echo "  dpkg-deb -x ngspice_*.deb PCB/tools/ngspice" >&2
  exit 1
fi
ln -sfn "$PCB_ROOT/tools/ngspice/usr/bin/ngspice" "$PCB_ROOT/tools/bin/ngspice"

if [[ ! -f "$PCB_ROOT/tools/freerouting/freerouting-2.0.1.jar" ]]; then
  echo "Freerouting jar missing: tools/freerouting/freerouting-2.0.1.jar" >&2
  echo "Download Freerouting 2.0.1 from https://github.com/freerouting/freerouting/releases" >&2
  exit 1
fi

KICAD_MCP_SERVER="${KICAD_MCP_SERVER:-$HOME/KiCAD-MCP-Server/dist/index.js}"
KICAD_PYTHON="${KICAD_PYTHON:-$HOME/KiCAD-MCP-Server/.venv/bin/python}"
if [[ ! -f "$KICAD_MCP_SERVER" ]]; then
  echo "KiCad MCP server is not built at $KICAD_MCP_SERVER" >&2
  echo "Clone https://github.com/mixelpixx/KiCAD-MCP-Server, pin the SHA from docs/tools-deploy.md, build it, then set KICAD_MCP_SERVER and KICAD_PYTHON." >&2
  exit 1
fi
if [[ ! -x "$KICAD_PYTHON" ]]; then
  echo "KiCad MCP Python is not executable: $KICAD_PYTHON" >&2
  echo "Set KICAD_PYTHON to a Python that can import pcbnew. See docs/tools-deploy.md." >&2
  exit 1
fi

chmod +x "$PCB_ROOT"/tools/bin/* "$PCB_ROOT"/scripts/*.sh "$PCB_ROOT"/scripts/*.py
"$PCB_ROOT/scripts/check_deps.sh"
echo "environment ready"
