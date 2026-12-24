# Rev 2.2: XT30 copper fix and full re-export (2026-12-24)

DRAFT export, not a production release. The XT30 fix and these outputs are not independently reviewed. Nothing ordered, nothing committed. Board backups taken before the edit: `PCB/.work/xt30fix/backup/`.

## Changes

Both boards:

- `XT30U.2` (GND pin): local pad clearance 0.5 mm (footprint on the board only; the library footprint is unchanged, DRC warning counts did not rise). It applies to every other net on all layers.
- F.Cu `PWR_G` moved to the middle of the gap between the XT30 pins (TA6586 x 176.375, DRV8874 x 176.45). It still runs between the pins: the gap is 1.5 mm, so 0.5 mm per side fits. It was not rerouted around the connector.
- `BAT_SYS` vias next to the pin moved 0.13 to 0.3 mm to meet the new clearance: TA6586 (178.9,107.6) to (178.9,107.33), (179.8,107.6) to (179.8,107.47), (180.5,108.2) to (180.71,107.96); DRV8874 (179.5,107.6) to (179.5,107.38), with its F.Cu track end.
- TA6586 only: `GND` via (176.92,108.72) moved to (177.16,108.72), with its B.Cu track end, to clear the new `PWR_G` path.
- Zones refilled and saved by pcbnew, which also reorders zone blocks in the file (large text diff; zone, teardrop and via counts unchanged).

Self-build documents:

- `make_checklists.py`: DRV8874 soldering order (U6/U7 first); bridge and continuity checks after XT30 and SW1 on both boards. The `PWR_G` check says SW1 OFF, because with SW1 ON the gate reads about 47k to GND through R32. SW1 frame-leg check now also names BAT_RAW.
- `make_assembly_drawings.py`: C40 removed from the enlarged switch detail. After a6f86f4 moved C40 away from the switch, the first re-export drew the detail stretched and cut off the page. C40 is now labelled in place.

## Measurements (pcbnew, zones refilled; scripts `.work/xt30fix/measure.py`, `solve.py`)

| | TA6586 before | after | DRV8874 before | after |
| --- | ---: | ---: | ---: | ---: |
| XT30U.2 to BAT_RAW (B.Cu), mm | 0.20 | 0.50 | 0.20 | 0.50 |
| XT30U.2 to BAT_SYS, smallest on any layer, mm | 0.20 | 0.50 | 0.20 | 0.50 |
| PWR_G to XT30U.1 (BAT_RAW pin), mm | 0.375 | 0.55 | 0.775 | 0.625 |
| PWR_G to XT30U.2 (GND pin), mm | 0.875 | 0.70 | 0.475 | 0.625 |
| BAT_RAW strips at y 113.8, F.Cu, mm | 0.949 + 0.899 | same | 0.949 + 0.899 | same |
| BAT_RAW strips at y 113.8, B.Cu, mm | 0.949 + 0.899 | same | 0.949 + 0.899 | same |
| BAT_RAW vias in the neck solve | 8 | 8 | 8 | 8 |
| BAT_RAW XT30U.1 to Q2 source, mOhm (calculated) | 0.518 | 0.532 | 0.511 | 0.531 |
| Peak density B.Cu, 99.5th percentile, A/mm | 3.31 (6.6 A) | 3.42 | 1.75 (3.5 A) | 1.81 |

BAT_SYS resistance was not re-solved after the via moves and the wider antipad.

## DRC (`--severity-all --schematic-parity --all-track-errors --refill-zones`)

| Board | Errors | Unconnected | Parity | Warnings |
| --- | ---: | ---: | ---: | --- |
| TA6586 | 0 | 0 | 0 | 23: lib_footprint_mismatch 9, silk_overlap 5, silk_over_copper 9 |
| DRV8874 | 0 | 0 | 0 | 21: 9, 3, 9 |
| panel (no parity) | 0 | 0 | n/a | 80: lib_footprint_issues 44, silk_over_copper 24, silk_overlap 10, lib_footprint_mismatch 2 |

Reports: `reports/drc/rev22-xt30fix-{TA6586,DRV8874}.json`, `fab/reports/MiniSumo_*.drc.json`. ERC not rerun (no schematic change). On the panel, XT30U.2 to non-GND copper is 0.50 mm or more (F.Cu, In2, B.Cu).

## check_assembly.py

    panel: placed 59, BOM lines 18, unique LCSC 18: Basic 11, Extended 7
    TA6586: placed 29, BOM lines 16, unique LCSC 16: Basic 9, Extended 7
    DRV8874: placed 30, BOM lines 16, unique LCSC 16: Basic 10, Extended 6
    OK: placed = top SMD - HAND - DNP; BOM == CPL designators; panel == boards

## CPL diff against the committed files (all from a6f86f4; today's fix moves no footprint)

| File | Ref | Old x, y, rot | New x, y, rot |
| --- | --- | --- | --- |
| panel | R1 | 26.1418, 67.9050, 90 | 64.9418, 67.0050, 90 |
| panel | C36 | 75.9418, 83.0050, 0 | 75.9418, 82.7050, 0 |
| panel | C119 | 49.6418, 21.2530, 90 | 49.2418, 22.9280, 180 |
| panel | C121 | 62.9418, 21.2530, 90 | 62.5418, 22.9280, 180 |
| panel | C136 | 75.9418, 40.9530, 0 | 75.9418, 40.6530, 0 |
| TA6586 | R1 | 26.1420, 16.8530, 90 | 64.9420, 15.9530, 90 |
| TA6586 | C36 | 75.9420, 31.9530, 0 | 75.9420, 31.6530, 0 |
| DRV8874 | C19 | 49.6420, 12.2530, 90 | 49.2420, 13.9280, 180 |
| DRV8874 | C21 | 62.9420, 12.2530, 90 | 62.5420, 13.9280, 180 |
| DRV8874 | C36 | 75.9420, 31.9530, 0 | 75.9420, 31.6530, 0 |

All on Top. These are the factory parts the re-verification listed. 0603/0805 parts have no rotation offset, so CPL rotation equals the KiCad rotation. The raw, PCBWay and Elecrow panel CPLs changed in the same five rows. BOMs, hand lists and `purchase_rev22.csv` are unchanged.

## Gerber and drill

- Panel 80.02 x 98.10 mm. The shipped panel `Edge_Cuts` Gerber was plotted and viewed: 4 mm gaps, two tabs on every board edge, rails free ([render](img/2026-12-24-rev22-xt30fix-panel-edge-gerber.png)). Arcs are approximated by the plot script; mouse-bite holes are in the NPTH file and were not viewed.
- Drill: panel 722 PTH + 60 NPTH, TA6586 349 + 4, DRV8874 373 + 4. The rise over the last export (676, 322, 354) equals the vias added in a6f86f4 (TA6586 +27, DRV8874 +19).
- All six Gerber zips match their loose folders byte for byte (15 files each); the three quote zips match their sources. Job files say revision 2.2.

## Files and SHA-256 (paths relative to `PCB/fab/`)

    19143ceab8ea94de301ea7ee77076650a48683fd0466a6bac07a062a0200d46a  MiniSumo_Rev22_quote_package.zip
    f19ba61a73022ae734f56324a7d1af80447380795f676a992b33be16d821c90d  MiniSumo_panel_gerber_drill.zip
    f19ba61a73022ae734f56324a7d1af80447380795f676a992b33be16d821c90d  quote/MiniSumo_panel_gerber_drill.zip
    2ff6a9ef764f4eac922931a2a31061fcfaa530b8ef7cba26f1720f9940dca810  MiniSumo_TA6586_gerber_drill.zip
    7985b5fd7e1c4007644e1fab8829fe73f51a07a1fa67ad85937d87a93b1acf32  MiniSumo_DRV8874_gerber_drill.zip
    dc1d2ea333a9c7e7dc14fe6874a5a51f5cdc03138a371be61e94c75b1e448143  quote_split/MiniSumo_TA6586_quote.zip
    cc765e51c610eff54f0e40775a41c28eddb10c5745d3f006a262bef1b851b67f  quote_split/MiniSumo_DRV8874_quote.zip
    d955b432da042e3637d21e2887759ffdc8107539b6503c2dc880dd94a2f28bdb  assembly/panel_JLCPCB_BOM_SMD.csv
    987434c60ab79f155a9a038b949d469226f6b1d8cf00f027ea62591cc530094f  assembly/panel_JLCPCB_CPL_SMD.csv
    87adc8e189b1e26f7a6ea77fc155a0a8ac15ebfb2cdd8b7cbd256a7f75ec6615  assembly/panel_handsolder_THT.csv
    174f333fb60a398686451e62305616b763e604688e3861cc28e9cc2454bd3d08  quote_split/TA6586/assembly/TA6586_JLCPCB_BOM_SMD.csv
    7dcc30c1b391508903394437ed1ef167f245b6e473ab43dd8419bd8028976e16  quote_split/TA6586/assembly/TA6586_JLCPCB_CPL_SMD.csv
    bddae748da80537fae5577487c995122f97505842784b0eb9b62b7855bc3445e  quote_split/TA6586/assembly/TA6586_handsolder_THT.csv
    c9eaea9fe8b13a28c2696c8ad45076d8e8a5a7d7a426e1b04de04eac5f11f843  selfbuild/assembly_TA6586_bottom.pdf
    7b06ad047efc337320dc62eaf6392eab20f0ba37b7a1eeb88ef0060440f23667  selfbuild/checklist_TA6586.md
    12b6b18787f9755788b66b1edd39aa15e0c9146c3efe70f7eeb93dc5642d5fd9  quote_split/DRV8874/assembly/DRV8874_JLCPCB_BOM_SMD.csv
    b8d73e33ae7d53e8d289dabc301fb8e061643d554adf7167631549d9ae7c6b71  quote_split/DRV8874/assembly/DRV8874_JLCPCB_CPL_SMD.csv
    19df4874cb86eba144b1cefd1dabf0e8096eb4764e8ef5a7b93bbf8c0d108685  quote_split/DRV8874/assembly/DRV8874_handsolder_THT.csv
    c03fbc9f92b1e1758743cce650853f8a1a990b3b95ee9c04e23051a9e81029e1  selfbuild/assembly_DRV8874_bottom.pdf
    185a4a1e88568703bcf7bf59933c3cff5376344f5e1baebeb804e3dcedd104ad  selfbuild/checklist_DRV8874.md
    09e97a1e26fbdb52ac676fcd521506a5f799d1bca9bdad72e0e9661d946e6df9  selfbuild/purchase_rev22.csv
    0b17909d3bfd68165266e634be6e4519bdbf6d187183767d57bd1b90be8dbc5b  ../panel/MiniSumo_panel.kicad_pcb
    2bce6a2d5c9e958b8fbda290dd64e97e9aa0307d95e471cbd4459a7441295abb  ../boards/TA6586/MiniSumo_TA6586.kicad_pcb
    6440a0d1620c4db00db499886ea4b01626289401c35eb638e376c51dcd3e284b  ../boards/DRV8874/MiniSumo_DRV8874.kicad_pcb

## Not checked

- Independent review of the XT30 fix and of this export.
- Fabricator viewer/CAM and JLCPCB placement preview; live stock and prices.
- Gerbers other than the panel outline were not viewed. Top assembly drawings were not viewed; only the two bottom ones.
- XT30 body against the DRV8874 screw head (dry-fit), R18/R19 value if DRV8876 is fitted: still open from the re-verification.
- Printed drawing scale, hardware measurements.
