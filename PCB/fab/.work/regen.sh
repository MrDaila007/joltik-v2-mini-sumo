#!/usr/bin/env bash
# usage: regen.sh <board.kicad_pcb> <name> <outdir> <origin:aux|abs>   (run from PCB/, paths relative to PCB/; flatpak /tmp is private, so stay in the repo)
set -euo pipefail
B=$1; N=$2; O=$3; M=$4
mkdir -p "$O"
L=F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts
OR=(); DO=absolute; if [[ $M == aux ]]; then OR=(--use-drill-file-origin); DO=plot; fi
kicad-cli pcb export gerbers --check-zones --subtract-soldermask "${OR[@]}" --layers $L --output "$O" "$B" > "$O/gerber.log" 2>&1
kicad-cli pcb export drill --output "$O" --format excellon --drill-origin $DO --excellon-separate-th --generate-map --map-format pdf --generate-report --report-path "$O/$N-drill_report.txt" "$B" > "$O/drill.log" 2>&1
flatpak run --command=python3 org.kicad.KiCad fab/.work/mkjob.py "$PWD/$B" "$PWD/$O" "$N" >> "$O/drill.log" 2>&1
ls "$O"
