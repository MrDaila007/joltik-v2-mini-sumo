#!/usr/bin/env bash
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pcb-env.sh
source "$PCB_ROOT/scripts/pcb-env.sh"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <board.kicad_pcb> [report.json]" >&2
  exit 2
fi

BOARD="$1"
OUT="${2:-$PCB_ROOT/reports/drc/$(basename "${BOARD%.kicad_pcb}").drc.json}"
mkdir -p "$(dirname "$OUT")"
kicad-cli pcb drc --format json --severity-all --schematic-parity --refill-zones --exit-code-violations --output "$OUT" "$BOARD"
echo "$OUT"
