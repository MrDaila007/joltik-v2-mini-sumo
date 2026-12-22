# Charger port redesign for the Rev 2.2 board

Date: 2026-12-22. Branch `rev2.2`. Proposal only: no existing CAD file was edited. Nothing was committed.

Labels: **M** = measured on the imported assembly (FreeCAD, `PCB/.work/cadrev/orig.step`). **A** = assumed.
Frame: as in `2026-12-22-packaging-plan.md` (+Y to the rear, board top Z 26.6 on 2.0 mm bosses).

## 1. What the port is

| Fact | Source |
| --- | --- |
| Holds an **XT30U-M** (10.2 mm body, X 59.5..69.7) and a **JST-XH 4-pin** (12.3 mm body, X 43.2..55.5), both facing rearward, flush with the rear face | M by size and position; the archive has `Assem_Power_port.SLDASM`, `XT30U-M.SLDPRT`, `JST - XH ... 4Pin` (names matched to bodies: A) |
| 4 pins = 3S balance connector, so the XT30 is most likely the charge lead: the pack is charged from the rear without opening the robot | A, confirm |
| Connectors drop into two open-top cutouts and are held by the steel top plate | M |
| 4 rear M3 (Y 84.8) with nuts from below clamp the port under the top plate; the outer two (X 27.6, 71.5) also hold the servo mount | M |
| The two arms carry only one screw each into the top plate (22.5 / 75.5, Y 59.3). No other body uses those axes. The arms hold no connector | M |

The arm ear screws do not survive the packaging plan anyway: the top-plate opening (to Y 60.5) removes those two plate holes.

Today (M): arms start at Y 56.3, board edge is Y 58.38 (2.1 mm over, 25.9 mm3), and the left arm also clips the switch body box (A).

## 2. Options

![options](2026-12-22-charger-port-options.png)

All three: FDM PETG, same print orientation, same 4 rear holes, nut pockets and connector cutouts, so charging stays as it is. Footprint unchanged. Mass at PETG 1.27 g/cm3, 100 % (A).

| | A: trim tips | B: rear block only | C: short arms, new ears |
| --- | --- | --- | --- |
| Change | cut arms at Y 59.4, ears gone | cut arms off at the rear bar (Y 81.2) | arms start Y 61.3, 1 mm narrower each side; new ears at (23.5 / 74.5, 64.3), M3 with nut pocket |
| Size X x Y x Z, mm | 57 x 29.4 x 9 | 57 x 7.6 x 9 | 56..57 x 27.5 x 9 |
| Volume mm3 / mass g | 2606 / 3.31 | 1855 / 2.36 | 2447 / 3.11 |
| Mass change | -0.1 g | **-1.1 g** | -0.3 g |
| Gap to board STEP, both variants | 1.02 | 22.8 | 2.9 |
| Gap to switch body / knob (A boxes) | 1.7 / **0.91** | 23.5 / 19.5 | 3.6 / 1.2 |
| Gap to XT30 plug box (A) | 8.9 | 30.7 | 10.8 |
| Gap to tyre | 1.3 | 1.5 | 1.0 |
| Screws | 4 | 4 | 6 |
| Other parts to change | none beyond the plan | none beyond the plan | 2 new holes in the steel crossbar; servo mount relief (ear screw heads overlap it, 7..12 mm3) |

**A.** Pro: smallest edit; arms still separate the motor wires from the wheels. Con: two free cantilevers about 22 mm long that hold nothing and can snag or crack; board gap only just 1 mm; knob gap 0.91 misses the 1 mm target unless the left arm is also shaved 0.5 mm.

**B.** Pro: clears everything by a wide margin; simplest and fastest print (a flat bar); frees the space over the rear for motor wires and the switch; lightest. The joint that carries plug-in force is unchanged (4 x M3, bar flat on the plate, force about 3 mm below the plate face), so strength at the connectors is the same. Con: the motor wires lose the arms as a fence against the wheels: tie or sleeve them.

**C.** Pro: keeps two extra screws under the rear of the top plate. Con: more holes in an already narrow crossbar, a servo mount change, most work. The extra screws tie only the 1 mm plate to a thin PETG arm, so the stiffness gain is small (A, not analysed).

## 3. Recommendation: B

The arms only existed to reach two screws that the new top-plate opening removes. Keep the rear block as it is.

Implementation: in a copy of `charger_port`, cut everything with local Y < 24.9 (the rear bar front face) and break the two new edges R1. Then: assembly interference check, one test print with the real XT30 and JST-XH in it.

This replaces change 5 ("trim the two arm tips") and section 2.5 of the packaging plan. The cable list there ("motor wires down through the U of the port") becomes "tie the motor wires clear of the wheels".

## 4. Notes and open points

- The 0.1 mm walls between holes H3/H4 and the XT30 cutout remain in all options (existing defect, see the 2026-12-20 design report). Fixing it means moving holes shared with the top plate and servo mount.
- The XT30U-M in the port and the XT30U on the board are two different connectors. How they are wired is not in the files. If the port is in parallel with the battery, it is live at the rear even with SW1 off: fit a cap for matches. Charge with SW1 off.
- Not checked: real connector and switch samples, mated charger plug access, FEA. Switch boxes come from the drawing, not a sample.

## 5. Questions for the owner

1. Is the port for charging (XT30 + 3S balance)? How does the battery reach the board: a Y-lead to both XT30s, or is the battery moved between them?
2. Does anything real screw into or hang on the two arm tips that the model does not show?

Scratch: `CAD/cad/solidcraft/_plan_v22/charger_port/` (FreeCAD scripts, `port_A/B/C.step`; SolidCraft was not used because the study cuts the imported solid).
