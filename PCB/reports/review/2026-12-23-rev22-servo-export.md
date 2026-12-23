# Rev 2.2: servo silk fix, GP9 fit rule and re-export (2026-12-23)

DRAFT export, not a production release. The silk edit and these outputs are not independently reviewed. Nothing ordered, nothing committed.

## Changes

- Both boards: the rotated `GVS` text at J_SERVO1 is replaced by horizontal `G` (left of pin 1, GND) and `S` (right of pin 3). Silk text only.
- `fab/selfbuild/make_checklists.py`, `make_assembly_drawings.py`: GP9 fit rule at the top of each checklist and above each drawing view.
- Same rule added by hand to `fab/README.md`, `fab/quote_split/README.md`, `fab/quote_split/{TA6586,DRV8874}/README.md`, `fab/selfbuild/README.md`. Hand-solder counts in the per-board READMEs: 44 and 45.
- `ORDER_NOW.md` does not list R16 and is marked Rev 2.1; not edited.
- Full re-export: panel, Gerber/drill, BOM/CPL, hand lists, drawings, checklists, purchase list, quote zips.

| Build | Fit | Leave open | Firmware |
| --- | --- | --- | --- |
| Servo (default) | R34, J_SERVO1, J_SERVO2 | R16 | defaults |
| Centre sensor | R16 | R34, J_SERVO1, J_SERVO2 | `#define GP9_CENTRE_SENSOR` / `make GP9=sensor` |

## DRC (`--severity-all --all-track-errors --refill-zones`; boards with `--schematic-parity`)

| Board | Errors | Unconnected | Parity | Warnings |
| --- | ---: | ---: | ---: | --- |
| TA6586 | 0 | 0 | 0 | 24: lib_footprint_mismatch 9, silk_overlap 5, silk_over_copper 10 (= baseline) |
| DRV8874 | 0 | 0 | 0 | 22: 9, 3, 10 (= baseline) |
| panel | 0 | 0 | n/a | 83 (was 78): +4 lib_footprint_issues (servo headers, no library in the panel project), +1 silk_over_copper (longer `JP102` label reaches pad 1 of J_SERVO2_2; panel only, mask-clipped, cosmetic) |

ERC not rerun (no schematic change; 0 in the servo verification).

## check_assembly.py

    panel: placed 59, BOM lines 18, Basic 11, Extended 7
    TA6586: placed 29, BOM lines 16, Basic 9, Extended 7
    DRV8874: placed 30, BOM lines 16, Basic 10, Extended 6
    OK: placed = top SMD - HAND - DNP; BOM == CPL designators; panel == boards

## Checks

- R34 (C23138; panel R34/R134) and J_SERVO1/2 (panel also `_2`) are in the hand lists, checklists and drawings, and in no JLCPCB BOM/CPL.
- `purchase_rev22.csv`: R34 C23138 (order 100), J_SERVO1 and J_SERVO2 headers (order 5 each). The headers have no MPN/LCSC code and no price.
- Hand-solder (panel / TA6586 / DRV8874): bottom SMD 55/27/28, top SMD 6/2/4, THT 28/15/13. DNP 6/3/3.
- Panel 80.02 x 98.10 mm, each board 80.02 x 38.05 mm. The shipped panel `Edge_Cuts` Gerber was plotted: board edges closed, two tabs per edge, rails free ([render](img/2026-12-23-rev22-servo-panel-edge-gerber.png)). Arcs approximated by the plot script; mouse-bite holes are in the NPTH file, seen on a board-file render.
- Drill: panel 676 PTH + 60 NPTH, TA6586 322 + 4, DRV8874 354 + 4.
- All six Gerber zips match their loose folders byte for byte (15 files each). Job files say revision 2.2.

## Files and SHA-256 (paths relative to `PCB/fab/`)

    2893859427f3c8f4367363276e2707a4c9272088ed39f6e06fe0a900261c7789  MiniSumo_Rev22_quote_package.zip
    bc253a0fe8cddab9a7d21b36a56c0811f0645c75a78d7b72e17374f23ce03d2f  MiniSumo_panel_gerber_drill.zip
    bc253a0fe8cddab9a7d21b36a56c0811f0645c75a78d7b72e17374f23ce03d2f  quote/MiniSumo_panel_gerber_drill.zip
    d9e43d2d85657c44b3a9fee3ad7eb8d8e5a4892830cdc6f9a8993295cdf3de9e  MiniSumo_TA6586_gerber_drill.zip
    4db28e50a8df40b05f64baeee3615b1b846998a3d6e072db7e8b03a8d6b0ecf7  MiniSumo_DRV8874_gerber_drill.zip
    35112a4cc87819c420b4eb2723e64ceff7f8e8e980ae6ecd17bd047d2a0d2a6d  quote_split/MiniSumo_TA6586_quote.zip
    a8da86814c09658d1f16594d191834bd9a7061301359c0255aef851b75c2a311  quote_split/MiniSumo_DRV8874_quote.zip
    d955b432da042e3637d21e2887759ffdc8107539b6503c2dc880dd94a2f28bdb  assembly/panel_JLCPCB_BOM_SMD.csv
    aed0b869750365915282bd078378e572f4d82042241f4b53d82bbb7d7d935970  assembly/panel_JLCPCB_CPL_SMD.csv
    87adc8e189b1e26f7a6ea77fc155a0a8ac15ebfb2cdd8b7cbd256a7f75ec6615  assembly/panel_handsolder_THT.csv
    174f333fb60a398686451e62305616b763e604688e3861cc28e9cc2454bd3d08  quote_split/TA6586/assembly/TA6586_JLCPCB_BOM_SMD.csv
    bf0309080b36a199c0445ac3d42c21e0ed79392513194aaf645b87753701286f  quote_split/TA6586/assembly/TA6586_JLCPCB_CPL_SMD.csv
    bddae748da80537fae5577487c995122f97505842784b0eb9b62b7855bc3445e  quote_split/TA6586/assembly/TA6586_handsolder_THT.csv
    73f563e735851f5e573bb405137c4588acf17166d64bb1934ece7bd7ba06562a  selfbuild/assembly_TA6586_bottom.pdf
    6e62e4656fc7daf62dcf655baf723d9adad07eb81b8d64d155a1821579013c5c  selfbuild/checklist_TA6586.md
    12b6b18787f9755788b66b1edd39aa15e0c9146c3efe70f7eeb93dc5642d5fd9  quote_split/DRV8874/assembly/DRV8874_JLCPCB_BOM_SMD.csv
    a05d6229e201baee1a2b14487d7b1283ab3d511594a0b3ef24951bf506ed1be8  quote_split/DRV8874/assembly/DRV8874_JLCPCB_CPL_SMD.csv
    19df4874cb86eba144b1cefd1dabf0e8096eb4764e8ef5a7b93bbf8c0d108685  quote_split/DRV8874/assembly/DRV8874_handsolder_THT.csv
    b9cd15fcf0928f7b6e11b1ddfa50f0170de113e5c157e24d25de9c046b2981a4  selfbuild/assembly_DRV8874_bottom.pdf
    11223d43a3b3efc69fdee4b026d4674825f51f072a67df9f4c21805b1a9c28fd  selfbuild/checklist_DRV8874.md
    09e97a1e26fbdb52ac676fcd521506a5f799d1bca9bdad72e0e9661d946e6df9  selfbuild/purchase_rev22.csv
    c29f4894c5bab0f6b7abc0130012668627f6ad7de1342ad2012b1400fb1a01f4  ../panel/MiniSumo_panel.kicad_pcb
    71ae440f1defec042cbbb0cd2888b79f5aabaa733cdf87d9a2405d4aa6b89a78  ../boards/TA6586/MiniSumo_TA6586.kicad_pcb
    c75645e762aa9b9e68fdc704a4812ab62cbabb0b850df17cd839f2cba9817420  ../boards/DRV8874/MiniSumo_DRV8874.kicad_pcb

## Not checked

Fabricator viewer/CAM and placement preview; live LCSC stock and prices (C23138 included); purchase of servo headers; drawing legibility beyond TA6586 bottom and DRV8874 top; printed scale; firmware on hardware; independent review of the silk edit and export. `MiniSumo_Rev22_quote_package.zip` (factory quote) holds no checklists or README, so it does not carry the GP9 rule; the per-board quote zips do.
