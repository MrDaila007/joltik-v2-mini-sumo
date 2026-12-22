#!/usr/bin/env bash
# Rev 2.2 export from the prep.py work copies. Run from PCB/ with pcb-env.sh sourced.
set -euo pipefail
W=fab/.work
for pair in panel7:MiniSumo_panel split_TA6586:MiniSumo_TA6586 split_DRV8874:MiniSumo_DRV8874; do
  d=$W/${pair%:*}; n=${pair#*:}; out=$d/out
  [[ -e $out ]] && gio trash -- "$out"
  bash $W/regen.sh $d/$n.kicad_pcb $n $out aux > $d/regen.log
  for i in 1 2; do for f in $out/$n-In$i*.g$i; do [[ $f == *-Inner$i.g$i ]] || mv -n -- "$f" "$out/$n-Inner$i.g$i"; done; done
  flatpak run --command=python3 org.kicad.KiCad $W/mkjob.py "$PWD/$d/$n.kicad_pcb" "$PWD/$out" $n >/dev/null
done
tools/bin/kicad-python $W/dump.py $PWD/$W/panel7/MiniSumo_panel.kicad_pcb $PWD/$W/panel_fp.json
kicad-cli pcb export pos --format csv --units mm --side both --use-drill-file-origin -o $PWD/$W/panel_pos_raw.csv $PWD/$W/panel7/MiniSumo_panel.kicad_pcb
for B in TA6586 DRV8874; do
  tools/bin/kicad-python $W/dump.py $PWD/$W/split_$B/MiniSumo_$B.kicad_pcb $PWD/$W/split_$B/fp.json
  kicad-cli pcb export pos --format csv --units mm --side both --use-drill-file-origin -o $PWD/$W/split_$B/pos_raw.csv $PWD/$W/split_$B/MiniSumo_$B.kicad_pcb
done
cd fab
python3 make_assembly.py
python3 make_assembly_split.py TA6586
python3 make_assembly_split.py DRV8874
python3 check_assembly.py
