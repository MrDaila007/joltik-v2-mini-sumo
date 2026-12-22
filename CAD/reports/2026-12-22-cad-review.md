# CAD review: Joltik V2 with the Rev 2.2 boards

Date: 2026-12-22. Branch `rev2.2`. No CAD model or PCB file was edited. Nothing was committed.

Labels: **M** = measured from models or tool output. **A** = assumed, not verified.

## Verdict

The Rev 2.2 board matches the chassis mounting ledges, but **the current assembly cannot take the board as it is**: it hits the charger port, sits flat on the battery, and the top plate covers the start/mode buttons and part of the power switch.

## Method and limits

- Geometry: `CAD/Joltik2.0 Assembly.sc` (137 bodies, includes purchased parts) exported to STEP; boards from git `HEAD` exported with `kicad-cli pcb export step`; booleans in FreeCAD 0.19. Scratch and scripts: `PCB/.work/cadrev/`.
- Installed SolidCraft is flatpak 0.66.0 (setup file says 0.67.1). It warns "saved by a newer SolidCraft (format 95, reads up to 93)", and skips `records_blob` fields in the rebuilt assembly.
- Purchased bodies have no useful names. Battery, motors, sensors and servo are identified by size and position (A).
- The switch is not in `HEAD`. Its position is from the uncommitted working-copy board and `PCB/docs/design-decisions/rev22-power-switch.md` (SW1 pin 2 at 177.9, 113.8).
- Missing or unused 3D models, replaced by boxes (all sizes A unless said otherwise):

| Part | Box used |
| --- | --- |
| RP2040-Zero | PCB 23.5 x 18 x 1.0 flat on board, USB-C top 4.2 above board |
| OLED 0.91" | 35.25 x 12.25; underside 11 above board (owner-measured), thickness 2.9 |
| XT30U-M | 12 high, plug and wires to 22 |
| TSOP34838 | 6 x 5.3 x 7, lens facing away from the board edge |
| Sensor/start headers | 8.5 high, plugs to 22.5 |
| Switch KLS7-SS04-12F23-EG4 | 13 x 6.7 x 5.7, knob 3 x 3 x 4 (drawing, via the PCB doc) |
| Motor wires on M1/M2 | 4 high |

U6/U7 (DRV8874), U19, L1, HC-06 also have no model and no box. THT leads under the board are only partly modelled.

Assembly frame below: base plate bbox minimum at (0,0,0), +X width, +Y rear, +Z up, mm.

## 1. Model health (M)

- Original assembly: 137 solids, all valid.
- Rebuilt assembly `joltik_v2_assembly.sc`: opens, 18 bodies, 0 open, envelope 98.000 x 91.980 x 50.493, volume 103,096.2 mm3. Matches the 2026-12-20 report.
- All 13 part files open with one closed body; bounding boxes and volumes match their design reports.
- The rebuilt assembly has no PCB, battery, motors, sensors or fasteners.

## 2. Competition rules

| Rule | Result |
| --- | --- |
| Footprint < 100 x 100 | Pass: width 98.00, length 93.85 (Y -3.5 to 90.35, servo gears included) (M). Deployed flags are not modelled. |
| Mass < 500 g | **Open**, see below. |
| 0.1 mm feeler, 20 mm | Passes by geometry if the blade may ride up the inclined front plate (rules allow an inclined edge). |
| Sharp edges | **Risk**: lower edge of the 1 mm steel front plate is a 98 mm square cut. |
| Buttons/switch from top or side | **Fail** for KEY1/KEY3, switch partly covered (section 3). |
| IR receiver | **Risk**, limited view. |
| Protection | OLED, caps, XT30 stick out above the top plate; switch knob has no wall around it. |

Feeler detail: the tires' lowest point is Z -4.50, the front plate's is Z -3.06 (at Y -2.63). With only two wheels, the robot tips about 1.1 deg and rests on that front edge (A: centre of mass ahead of the axle at Y 72). Base plate underside is at Z 0. No screw heads are modelled below it.

Mass of custom parts (volumes M, densities A: steel 7.85, aluminium 2.70, silicone 1.15, PETG 1.27 at 100 % infill; the reports name materials but give no densities):

| Group | Volume mm3 | Mass g |
| --- | ---: | ---: |
| Steel: base, top, front, 2 sides, 2 weight boosts | 34,988 | 275 |
| Aluminium: 2 wheel discs | 9,422 | 25 |
| Silicone: 2 tires | 10,983 | 13 |
| PETG: chassis, 2 brackets, servo mount, charger port, logo, backing (material of backing unconfirmed) | 47,728 | 61 |
| **Total** | | **373** |

That leaves about 127 g for 2 motors, battery, board (with parts), 4 opponent sensors, 2 line sensors, servo, gears, screws and wires. None of these masses is known. Weigh them. The two weight boosts (about 59 g together) are the removable reserve.

## 3. PCB fit

The assembly has no main board. The chassis does have its seat:

| | Chassis ledges (M) | Board (M) |
| --- | --- | --- |
| Hole pattern | 75.000 x 25.000 | 75.00 x 25.02 |
| Hole diameter | 3.0, through 3.0 mm ledge | 3.0 NPTH |
| Width | cavity 80.0 | 80.02 |
| Seat height | Z 22.99 | 1.6 thick (STEP model 1.51) |

M2.5 screws with nuts under the ledges would fit (A).

Orientation: only **sensor headers to the front, motor pads / XT30 / switch to the rear** (option A) works. Turned 180 deg, the board cuts 812 mm3 into the chassis and 82 mm3 into the front plate.

Option A positions (M, from board data): board X 9.03 to 89.05, Y 20.33 to 58.38; RP2040 USB on the right; XT30 and switch rear left; TSOP rear right; KEY1 (63.2, 53.3), KEY3 (53.6, 53.3).

![iso](2026-12-22-review-pcbA-iso.png)
![top, top plate see-through](2026-12-22-review-pcbA-top.png)
![right](2026-12-22-review-pcbA-right.png)
![back](2026-12-22-review-pcbA-back.png)

### Interference, option A, board on the ledges

| Pair | Overlap mm3 | Meaning |
| --- | ---: | --- |
| board / charger_port | 21.3 | M. Board rear edge Y 58.38, port face Y 56.3: 2.1 mm over |
| board / chassis side wall | 0.7 | M. Zero width clearance |
| bottom parts / battery | 25 | M models. Battery top = ledge plane, no clearance |
| switch body, knob / top plate | 62, 5 | A boxes. Plate Z 27 to 28, switch top Z 30.3 |
| switch body / charger_port | 10 | A boxes |
| RP2040 USB-C / top plate | 27 | A boxes |
| motor wires / top plate | 20, 24 | A boxes |
| XT30 body / top plate edge | 1 | A boxes |

KEY1 and KEY3 centres are under solid top plate (M).

TA6586 variant: the DIP-8 drivers reach Z 28.3 and pass through the top-plate opening (M); their leads go 1.7 mm under the board onto the battery.

### Height stack (Z, ground is -4.5)

| Level | Z |
| --- | --- |
| Battery (49 x 28.35 x 18.11, X 24.5 to 73.5, Y 27.4 to 55.8) | 4.88 to 22.99 |
| Board | 22.99 to 24.59 |
| Top plate | 26.99 to 27.99 |
| Cans C11/C13 top (10.5) | 35.1 |
| OLED module (A thickness) | 35.6 to 38.5 |
| XT30 body / mated plug (A) | 36.6 / 46.6 |
| Servo mount top | 45.99 |

Board top to top plate: 2.4 mm. Under board: SMD 1.34 mm over the battery, D1 2.24 mm (outside the battery), DIP leads 1.71 mm, header and module leads unmodelled. **C14 is DNP and must stay unfitted**: it is on the bottom and 10.6 mm tall.

Spacers on the ledges: 1.5 mm clears the top plate, 2.0 mm already touches top parts (M). With 1.5 mm, trim leads to 1.2 mm or less and put insulating film on the battery and under the steel top plate (about 1 mm above the board).

### Access and wiring

- **USB**: the plug path (X 90 to 97) is blocked by the top plate and the right side panel (Z up to 27). Needs a notch in both, or remove the plate to program.
- **XT30**: free from above (M). Battery sits under the board; removing it means removing the board (4 screws).
- **Battery lead**: the rear gap is 0.5 mm (chassis to motor brackets). Route through the front: the gap between the board front edge (Y 20.3) and the front plate (about Y 12) and between the front sensors (X 40 to 56).
- **Sensor cables** (front, side, line): the board fills the cavity width, so they also come up through that front gap to the headers. Check bend room with real connectors.
- **Motor wires**: pads at about (32, 54) and (46, 54) are under the top plate, 2.5 mm high space; motors are at Y 64 to 80, Z 3 to 15. A path past the charger port is not defined.
- **Switch**: knob Y 58.4 to 61.7, above the left wheel, partly under the plate edge. Needs a top-plate notch (about 14 x 8) and a PETG guard that keeps the knob recessed.
- **IR**: the TSOP pokes through the plate opening. Rearward it is blocked by the charger port and top plate (up to Z 28) and partly by the servo mount (X below 74); forward by the OLED, caps and front plate. Test with the real remote from several directions, or move the receiver higher.

## 4. Conflicts and open questions, ranked

Blocking:
1. Board overlaps the charger port by 2.1 mm. Notch or move the port back 2.5 mm.
2. KEY1/KEY3 under the top plate: rule violation. Add openings or button caps.
3. No clearance board to battery. Add 1.5 mm spacers, or lower/flatten the battery.
4. Top plate vs switch: notch and guard.

Important:
5. Mass budget unproven (about 127 g for all purchased parts).
6. USB access.
7. IR line of sight.
8. Motor and battery wire paths not designed; keep them off the steel plate edges and wheels.
9. Width clearance 0: take 0.2 to 0.3 mm per side off the board edge or widen the cavity to 80.5.
10. OLED and caps stand 7 to 11 mm above the top plate unprotected: add a cover.
11. Break the front plate lower edge and corners (rules: no sharp contact surfaces).

Questions for the owner:
- Battery model, size and mass; motor model and mass; is the 49 x 28.35 x 18.11 body the battery used now?
- Is the RP2040-Zero soldered flat or on pin headers (adds about 2.5 mm)?
- Is the HC-06 fitted? Bluetooth on a competition robot may be read as remote control.
- May the top plate (steel, cut part) and charger port (print) be changed?
