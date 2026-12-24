# Rev 2.2: fixes for the two Opus layout reviews (24 December 2026)

Boards `boards/TA6586/MiniSumo_TA6586.kicad_pcb` and `boards/DRV8874/MiniSumo_DRV8874.kicad_pcb`. Schematics and BOM unchanged. Fab exports not touched, so **Gerbers, drill, CPL, panel and assembly drawings are now stale**. Not independently verified yet.

Edit script (re-creates both boards from the pre-edit backups): `.work/opus-fix/s/fix.py` with `geo.py` (grid router), `run.sh`, `measure.py`, `plot.py`. `.work/` is git-ignored.

## DRC

`kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones`

| Board | Errors / unconnected / parity | Warnings before (mismatch / silk_overlap / silk_over_copper) | After |
|---|---|---|---|
| TA6586 | 0 / 0 / 0 | 9 / 5 / 10 | 9 / 5 / 9 |
| DRV8874 | 0 / 0 / 0 | 9 / 3 / 10 | 9 / 3 / 9 |

JSON: `../drc/rev22-opusfix-TA6586.json`, `../drc/rev22-opusfix-DRV8874.json`.

## Items

Values are TA6586 / DRV8874, measured from the board files.

| # | Item | Status | Before | After |
|---|---|---|---|---|
| 1 | `BAT_RAW` cross-section at y 113.8 | done | B.Cu 0.88 mm (+0.93 mm dead end) | F.Cu 0.94 + 0.89, B.Cu 0.94 + 0.89 = 3.66 mm, both boards |
| 1 | `BAT_RAW` resistance XT30U.1 to Q2 source (2D solve, 35 um) | done | 1.78 / 1.78 mOhm | 0.67 / 0.66 mOhm |
| 1 | Vias 0.8/0.4; XT30U.1 connection | done | 0; 2 spokes, B.Cu only | 8 (4 left of source pads, 1 right, 1 left strip, 2 above Q2.1); solid on F and B (set on the zones) |
| 2 | `BAT_IN` narrowest B.Cu section | done | 0.87 / 0.35 mm | 1.39 / 1.39 mm |
| 2 | Vias at the Q2 end of the F.Cu strip | done | 1 / 0 | 4 / 4 |
| 2 | TA F.Cu `BAT_IN` strip end to end | **not done** | cut at y 112.7 | still cut: `U7_5` motor copper and the SW1 leg close it. B.Cu 1.39 mm and In2 2.86 mm carry the current |
| 2 | `BAT_SYS` vias at R4.2 | done | 3 / 3 | 7 / 7 (4 added; DRV uses F.Cu tracks, 2 of the new vias sit between the D1 pads) |
| 2 | TA U7.4 on In2 | done | 1.76 mm arc | solid |
| 3 | C40 to SW1.3 / screw axis | done | 0.21 mm / 2.73 mm | 8.3 and 7.7 mm / 7.1 and 7.2 mm (C40 moved next to C15) |
| 3 | U15.10 to C18.1 (TA) | done | 0.31 mm | 0.56 mm |
| 3 | SW1.2 to Q2.1 | **partial** | 0.38 mm | 0.47 mm. Q2 moved 0.09 mm; more breaks the 0.7 mm edge rule |
| 3 | Q2.8 to SW1 left leg | **partial** | 0.35 mm | 0.44 mm, same limit |
| 4 | 5.2 mm courtyards on 4 holes, F and B | done | none | on the boards and in the 4 library footprints. Resolved: C36 +0.3 mm, J_SERVO2 +0.12 mm, D1 (DRV) -0.45 mm |
| 5 | TA `START` to START_MODULE | done | 123.9 mm | 57.7 mm |
| 5 | TA `SDA` to OLED / INA237 | done | 150.2 / 106.4 mm | 27.2 / 64.4 mm |
| 5 | TA `SCL` to INA237 | done | 79.4 mm | 70.2 mm |
| 5 | DRV `SERVO_SIG` | done | 149.0 mm, 4 vias, 0.25 mm to motor copper | 34.7 mm, 2 vias, nothing within 1 mm of motor or battery copper |
| 5 | DRV `BIN_R` | done | 113.4 mm, 8 vias | 42.4 mm, 3 vias |
| 5 | Rerouted TA signals to motor copper | done | min 1.0 mm (battery copper 0.2 mm) | min 1.0 mm (battery copper 1.57 mm or more) |
| 6 | DRV B.Cu GND pour under U6/U7 | done | none | about 6 x 8 mm each on the thermal vias |
| 6 | R1 next to the `BAT_IN` source (both boards) | done | unfused `BAT_IN` track total 73 / 102 mm | 24 / 38 mm |
| 6 | DRV C19 / C21 VCP track | done | 9.3 / 9.3 mm | 4.3 / 4.3 mm |
| 7 | Duplicate segments | done | 12 / 6 | 0 / 0 |
| 7 | Acute nodes outside pads | **partial** | 15 / 23 | 5 / 18 (chains simplified; branch joints left) |
| 7 | Silk 0.12 to 0.15 mm on Q2, C40, C41, R31-R33 | done | 0.12 | 0.15 |
| 7 | Vias touching SMD pads | done for JLC parts | 4 / 4 pads | C11.2 on TA only (hand-soldered part, no free spot) / 0 |

## What else changed

- **Inner layer In2 now carries signal segments**, only where In2 was GND pour: TA `SDA` 21 mm, `SCL` 26 mm, `START` 9 mm, `VBAT_RAW` 9 mm; DRV `SERVO_SIG` 27 mm, `BIN_R` 10 mm. There was no free F/B passage through the west pin rows. In1 stays an unbroken GND plane.
- TA `SW_ON` diagonal under SW1 moved from F.Cu to In2 so it does not cut the `BAT_RAW` pour.
- `VBAT_RAW` (divider node) is now the long run: 42 mm on TA, 62 mm on DRV, down to 0.6 mm from battery copper, with no capacitor on that node. Check VBAT ADC noise with motors running.
- `PWR_G` is longer because C40 moved. It is a slow gate node held by C41.
- DRV D1 moved 0.45 mm. From `build_v22.py` (`d1_relief`) the body still falls inside the chassis relief with about 0.3 mm margin (estimate from coordinates, no 3D check).
- U19 / C37 reference texts moved; C40 and R1 references hidden.
- TA: `SEN_FR_OUT` shifted 0.25 mm beside C18; DRV: one `TX` bend shifted 0.1 mm beside J_SERVO2.
- Extra GND stitching vias, and short GND tracks on 5V_SEN pads to keep their thermal connections.
- Teardrops removed on the rerouted nets.

## Not checked

Gerbers, panel, 3D fit, XT30 body against the screw head (dry-fit still needed), thermal behaviour, any hardware. `xsec.py`, `spokes.py`, `plen.py`, `coupling.py` were re-run on TA (coupling with In2 added to its layer list). The DRV reviewer scripts need `shapely`, which is not installed here; `measure.py` gives the DRV numbers.

## Pictures

- `img/2026-12-24-opusfix-TA6586-power-corner.png`, `-DRV8874-power-corner.png`
- `img/2026-12-24-opusfix-TA6586-routes.png`, `-DRV8874-routes.png` (dotted = In2)
- `img/2026-12-24-opusfix-DRV8874-drivers.png`
