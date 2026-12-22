# Side opponent sensors moved to the side walls: study

Date: 2026-12-22. Study only, no CAD or PCB source edited. Robot frame: base plate minimum = 0, +X robot left, +Y rearwards, +Z up, mm.
**M** = measured from model or file, **A** = assumed.

## Findings

1. **The board in the owner's screenshot is not in the repo** (about 98 mm wide, chamfered front, 4-pin rows). Searched `PCB/boards` (Rev 2 and 2.2 outlines are 80 x 38; Rev 1 is 80 x 30), the panel, `CAD/`, and sibling project folders by file name only. The study uses the concept sketch and the CAD chassis.
2. **The current CAD model already has the side sensors at the wall** (M): window in the side panel Y 25.8..44.3, Z 4.8..17.7; module housing front face at X 98 / 0, flush with the outer face, right behind the front angled sensors. LEDs stick out 0.84, giving 99.7 width. These are cable-connected modules, not on the board.
3. **The modelled sensor is the Cytron MAKER-OBJECT**: 18.6 x 12.6 x 13.7 deep (datasheet). It has male pins, so it cannot plug into a male right-angle header. JSumo JS40F (17.7 x 11.5 x 12.6, [product page](https://www.jsumo.com/js40f-digital-distance-sensor-min-40-cm-range)) comes with a wire lead. Neither matches "a small board soldered on a right-angle header", so the real sensor is unknown.

**Cheapest solution: keep the cable-mounted module in the existing window.** No PCB or chassis change for the sensors. The rest of this study is for the plug-in variant.

## Plug-in variant: geometry

Assumed sensor: bare vertical board, 17.7 wide x 14 tall, PCB 1.6, optics 3.0 proud of the PCB, lens 10 below the pin axis (all **A**).
Header: 2.54 right angle, body ends 4.04 from the pin row, pins end at 10.04 (M, KiCad footprint).

![top](2026-12-22-side-sensor-top.png)
![section](2026-12-22-side-sensor-section.png)

Pin row distance inside the outer wall face = recess + optics + PCB + 4.04 = 0.46 + 3.0 + 1.6 + 4.04 = **9.1**.
For another sensor use the same sum with its own optics height and PCB thickness.

| Item | Value |
| --- | --- |
| Pin row X | **88.9** (left) and **9.1** (right) |
| Pin row from board edge | **2.1**, header body overhangs the edge by 1.9 |
| Board width | **84** (X 7..91), today 80; length unchanged |
| Pin row centre Y | **35.05** (middle of the existing window) |
| Header side | **bottom** of the board, pin axis Z 23.7 |
| Lens Z | 13.7 (A); inside the panel window if pin-to-lens is 6..18 |
| Lens face X | 97.54 / 0.46 |
| Robot width | **98.0** (today 99.7) |

Why the bottom side: on top, the sensor axis would be at Z 27.9, at top-plate level (27..28), and the lens would miss the side wall window.

Solder the sensor board against the plastic body, then **trim the pins**: factory length reaches X 98.9, outside the robot.

### Window

- Keep the existing 18.6 x 12.9 panel window (0.4..0.5 margin per side for a 17.7 board).
- Break the outer edge 0.5 x 45 deg. With 0.46 recess and a 25 deg half-angle (A), the beam grows only 0.2 before the outer face, so it is not clipped.
- Black divider between IR LED and receiver, against reflections inside the case.
- Side beam: nothing of the robot is outboard of X 98 / 0, so the chamfer and wheels cannot shadow it.

### Conflicts

| With | Result |
| --- | --- |
| **Side-panel screws** (Y 29.5 and 41.3, Z 20.5) and their nut slots | **Conflict**: they cross the sensor board. Move the screws (for example to Y 22 / 48, check bosses) or use another fixing |
| RP2040-Zero header row (X 86.2) | 2.7 away, clear; no need to move the module on an 84 board |
| C38 (right side, top) | about 1.35 pad centre to header pin: move C38 |
| R9 / R10 (bottom, X 84.7) | clear |
| Weight boosts (up to X 88, Z 14.9), battery (up to X 73.5) | clear |
| Mounting holes Y 22.8 / 47.8, bosses | clear of the header span Y 31.2..38.9 |
| Wheels (Y 58.5+), motor brackets, line sensors (Y < 15.4), front angled sensors (Y < 26.3) | clear |
| Solder tails above the board | trim to 0.3 or keep under the widened top-plate opening (the board top is 0.4 below the plate) |
| Assembly access | the board with soldered sensors sticks out to X 0.46..97.5 below the ledges and cannot drop in past them: the chassis needs open slots from the top, or solder the sensors after the board is seated |

## Changes needed

**PCB** (Rev 2.2, both `TA6586` and `DRV8874`, plus panel):
- outline 80 -> 84 wide;
- two bottom-side right-angle headers on `SEN_L` / `SEN_R` at KiCad x 106.21 and 186.01, y 97.0, replacing the side pins of the front sensor header;
- move C38; reroute; recheck the panel. The order and fab files change.

**Case:**
- chassis: cavity at board level 80.6 -> 84.6 (X 6.7..91.3), ledges kept; slot the side walls Z 11..25, Y 26..44;
- side panel: new screw positions, edge break on the window;
- top plate: opening still X 8.8..89.2 from the packaging plan; check the rails over the wider board (board corners now sit under the steel, 0.4 gap).

## Open questions

1. Which sensor exactly? Need a photo and: board width, height, thickness, optics height above the PCB, pin-row to lens-centre distance, hole row position.
2. 3 pins or 4? The sketch rows have 4; the Rev 2.2 opponent channels use signal, supply, GND.
3. Is the screenshot board a new design? If so, send the file. Its side rows would go 9.1 inside the outer case face (for the assumed sensor), not at the very edge.
4. Is the cable-mounted module (current CAD) acceptable instead?
