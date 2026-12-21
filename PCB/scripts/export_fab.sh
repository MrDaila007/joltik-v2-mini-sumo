#!/usr/bin/env bash
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pcb-env.sh
source "$PCB_ROOT/scripts/pcb-env.sh"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <board.kicad_pcb> [output-dir]" >&2
  exit 2
fi

BOARD="$1"
OUT="${2:-$PCB_ROOT/hardware/manufacturing/$(basename "${BOARD%.kicad_pcb}")}"
mkdir -p "$OUT/gerber" "$OUT/drill"
kicad-cli pcb export gerbers --check-zones --output "$OUT/gerber" "$BOARD"
kicad-cli pcb export drill --output "$OUT/drill" --format excellon --generate-map --map-format pdf "$BOARD"
echo "$OUT"
