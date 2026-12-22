# Rev 2.2 study: all SMD on the top side

22 December 2026. Study only: `boards/` not modified. Work copies and scripts in `PCB/.work/rev22_study/`.

## Verdict

| Board | Verdict | Board growth |
| --- | --- | --- |
| TA6586 | Fits geometrically, even with 0805 kept. 0603 downsizing recommended. Motor-supply decoupling C9/C10 gets worse | 0 mm |
| DRV8874 | Fits geometrically, even with 0805 kept. 0603 downsizing recommended. C9/C10 need a hand re-placement | 0 mm |

Routing was not attempted, so "fits" means placement only. It is not proven that the board routes.

## Area (mm2)

Grid 0.1 mm. Free = board minus 0.5 mm edge inset, 3 mm radius at each mounting hole, top courtyards, THT pads + 0.25 mm. "Power kept" also removes F.Cu motor and battery pours and their tracks of 0.5 mm or wider. Courtyards are bounding boxes. No footprint-blocking rule areas exist.

| Board | Parts to move | Needed 0805 / 0603 | Free, RP2040 flat (power free / kept) | Free, RP2040 on headers (power free / kept) |
| --- | --- | --- | --- | --- |
| TA6586 | 26 assembled + R9, R10 (DNP) | 255 / 226 | 1372 / 1258 | 1661 / 1547 |
| DRV8874 | 27 assembled + R9, R10 (DNP) | 252 / 221 | 1481 / 1331 | 1770 / 1620 |

All 16 combinations (board, mounting, size, power kept or not) placed every part. The area ratio is about 1:6, so the limit is position and routing, not area.

Stays on the bottom: test points and solder jumpers (bare copper, flat), C14 footprint (DNP, 470 uF, not placed). If C14 must go, delete it in the schematic.

## RP2040-Zero mounting decides the quality

The module outline (about 22.5 x 17.3 mm) covers the area where U16, U20, U22, U23, C17, C29 (and on DRV8874 U24, C31, C39, R1, R3) sit today.

- **flat** (module soldered on its castellations, nothing under it): 0 courtyard overlaps, but some parts move far.
- **raised** (module on pin headers, parts under it): parts stay almost in place. DRC then reports courtyard overlaps with U15 (TA 5, DRV 11), intended in this case. Needs the owner's confirmation of the mounting, the header standoff (2.5 mm assumed) and that the module underside is bare. Not verified.

## Trial placement (0603, power kept)

| Trial | Median / max move, mm | Courtyard overlaps | Unconnected | Shorts / clearance (old copper, unrouted trial) |
| --- | --- | --- | --- | --- |
| TA flat | 5.2 / 14.9 | 0 | 60 | 42 / 96 |
| TA raised | 2.0 / 7.9 | 5 (U15 only) | 57 | 46 / 80 |
| DRV flat | 3.6 / 14.9 | 0 | 60 | 53 / 50 |
| DRV raised | 0.0 / 5.3 | 11 (U15 only) | 55 | 42 / 58 |

Baseline DRC has only footprint-library warnings (TA 21, DRV 23) and 0 unconnected. Zones were not refilled in the trials. In the DRV raised report, DRC names some U15 overlaps as R5, C31 or C33: the swapped 0603 footprints share UUIDs (trial script artifact; fix before reusing the script).

PNGs (red = moved, blue line = from old position, grey = existing top, black = THT pads, orange = F.Cu motor/battery pours):

- `PCB/.work/rev22_study/TA6586_flat_top.png`
- `PCB/.work/rev22_study/TA6586_raised_top.png` (not visually inspected)
- `PCB/.work/rev22_study/DRV8874_flat_top.png`
- `PCB/.work/rev22_study/DRV8874_raised_top.png`

## Where parts go

| Group | Proposed place |
| --- | --- |
| U20, U22, U23 sensor buffers | Right of the RP2040 right pad column (flat) or under the module near today's position (raised) |
| U16 (front-centre buffer), and on DRV U24 | Below the module lower pad row (flat) or under it (raised) |
| U21, C27, C28 | Top edge between RP2040 and OLED header, below the sensor socket |
| C17, C26, C29 | Strip between the sensor socket and the module (C29 under the module if raised) |
| U17, Q1, R16, R22-R24 (TA) | Between module and OLED header, around U24/R1/R3 |
| R18-R21 (TA) | Above U6/U7 top pin rows, R18/R19 left of U6 |
| R1, R3, C39, R9, R10 (DRV) | Lower left near the mounting hole (flat) or under the module (raised) |
| R20-R23, C22 (DRV) | Strip between the C11/C13 cans and U6/U7 |
| C10, C15, C16, C37 | Right side around R4/U19 and XT30 |
| D1 (DRV) | Same XY, flipped. XT30 plug envelope not checked |

The scripted positions are a feasibility result, not a final layout.

## Decoupling distances (pad centre to IC pin, mm)

| Cap | Today | Flat | Raised |
| --- | --- | --- | --- |
| TA C9 (U6 pin 4, BAT_SYS) | 2.1 | 10.0 | 10.0 |
| TA C10 (U7 pin 4) | 2.1 | 4.7 | 4.7 |
| DRV C9 (U6 VM) | 0.6 | 5.4 | 5.4 |
| DRV C10 (U7 VM) | 0.5 | 5.0 | 5.0 |
| DRV C31 (U24) | 3.4 | 15.1 | 2.9 |
| C17 (U16) | 4.2 to 4.9 | about 19 (to nearest buffer) | 6.4 to 6.8 |
| C37 (3.3 V) | 2.2 to 3.1 | 6.2 | 6.2 |

Buck (C32-C36, U18, L1), INA237 Kelvin parts (R5, R6, C38) and R4 were not moved.

Fixes needed before this is acceptable:

- DRV C9/C10: spread the C18/C19 and C20/C21 columns by about 1.5 mm and put the 0603 100 nF level with the VM pin. Not trialled. This moves charge-pump parts and their routes.
- TA C9/C10: U6/U7 are DIP-8 through-hole, so a top cap cannot sit at the pin as it does from the bottom. C9 can go in the 2 mm gap between U6 and U7 or left of the lower pin row, over the BAT_SYS pour (the script treated the pour as blocked). Expect 3 to 6 mm (estimate).
- Flat mounting: move C29, C17 and C31 with their ICs, not to the nearest free spot to the old position.

## Rework estimate

- TA6586: 34 net names on moved parts (includes 5 unconnected NC pins, so 29 real), about 57 to 60 open connections, plus other F.Cu nets under new pads: U6_5, U7_5, U7_7 (motor outputs), and if flat also IR, KEY0, LINE_L, LINE_R.
- DRV8874: 28 net names (23 real), about 55 to 60 open connections, plus AIN_R, BIN_L, BIN_R, FC_VSEL, I_MOTOR_R, START, VCP_L, and IR (flat) or AIN_L (raised).
- Motor nets under new pads on TA6586 need a manual check: the rule is to keep that copper. F.Cu becomes crowded between the RP2040 and OLED header (U17 area), and signals that used the bottom side now need vias. In1 GND stays unbroken apart from via antipads.
- After routing: refill zones, DRC, redo CPL and rotation audit (all parts now Top), review by power/EMC.

Changing 0805 100 nF to 0603 uses C14663, already on the BOM, so it removes a BOM line (C49678) once the top-side 100 nF parts are changed too.
