#!/usr/bin/env bash
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pcb-env.sh
source "$PCB_ROOT/scripts/pcb-env.sh"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <board.kicad_pcb> [positions.csv]" >&2
  exit 2
fi

BOARD="$1"
OUT="${2:-$PCB_ROOT/hardware/manufacturing/$(basename "${BOARD%.kicad_pcb}").pos.csv}"
mkdir -p "$(dirname "$OUT")"
kicad-cli pcb export pos --output "$OUT" --format csv --units mm --side both "$BOARD"
echo "$OUT"
