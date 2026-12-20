#!/usr/bin/env bash
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pcb-env.sh
source "$PCB_ROOT/scripts/pcb-env.sh"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <schematic.kicad_sch> [report.json]" >&2
  exit 2
fi

SCH="$1"
OUT="${2:-$PCB_ROOT/reports/erc/$(basename "${SCH%.kicad_sch}").erc.json}"
mkdir -p "$(dirname "$OUT")"
kicad-cli sch erc --format json --severity-all --exit-code-violations --output "$OUT" "$SCH"
echo "$OUT"
