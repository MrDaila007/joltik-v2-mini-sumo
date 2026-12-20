#!/usr/bin/env bash
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pcb-env.sh
source "$PCB_ROOT/scripts/pcb-env.sh"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <schematic.kicad_sch> [bom.csv]" >&2
  exit 2
fi

SCH="$1"
OUT="${2:-$PCB_ROOT/hardware/manufacturing/$(basename "${SCH%.kicad_sch}").bom.csv}"
mkdir -p "$(dirname "$OUT")"
kicad-cli sch export bom --output "$OUT" "$SCH"
echo "$OUT"
