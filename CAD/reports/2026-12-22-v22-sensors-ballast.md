# v22: front sensors at 5 deg and low front ballast

Date: 2026-12-22. Branch `rev2.2`. Not committed. Original CAD files, metal parts and PCB sources not edited.
Frame: base plate bbox minimum = (0,0,0), +X width, +Y rear, +Z up, mm. **M** measured from models, **C** calculated, **A** assumed.
Follows [sensor research](2026-12-22-sensor-placement-research.md) and [top v22](2026-12-22-top-v22-report.md).

**Status: geometry checks pass, test-fit prototype. Mass is not verified: no purchased part has been weighed.**

## Design (before modeling)

FDM PETG chassis; ballast is flat steel (or tungsten) stock. Critical mates: front sensor casing 18.06 x 13 x 12.2 (M), front plate windows, weight boosts and their screws, base plate front opening. Expected: chassis envelope unchanged, ballast inside the base plate / chassis envelope.

## Front sensors

| Item | Before | Now | Wanted |
| --- | --- | --- | --- |
| Toe-out, deg (M) | 30 | **5** | 5 |
| Lens pair centre from centreline, mm (M) | 18 | **17** (X 32 / 66) | 24 |

24 mm is not possible without moving the front boost screws: at +-24 the casing overlaps each weight boost by 42 mm3 and each shim by 34 mm3 (M), over the screw at (21, 24.4). At +-17 the clearance to the boost is 0.38 mm (M). Screw heads are not modelled (by hand: about 0.3 mm clear with a 5.5 head).

Beam check (M, FreeCAD cones from both lens apertures, 120 mm long):

- 8 deg half-angle (A): **no clipping** by chassis, front plate (scoop) or anything else. Inner lens to window edge: only 0.06 to 0.13 mm.
- 15 deg margin case: inner lens clips the inner window edge (about 1 mm3 per side, X 37.6 to 39.5, Z 9.3 to 13.2). Widening each window toward the centre by **1.9 mm** there would clear it. Not edited, not needed at 8 deg.

Coverage model (C, A beam and 400 mm range; `sensor_coverage.py`, 8 deg):

| Layout | Seen now % | Ahead any / both % | Start facing centre, 600 mm % |
| --- | ---: | --- | ---: |
| Old 30 deg, +-18 | 35 | 0 / 0 | 37 |
| Built 5 deg, +-17 | 30 | 100 / 100 | 64 |
| Target 5 deg, +-24 | 31 | 100 / 100 | 66 |

So the lost 7 mm costs about 1 point.

Chassis changes: two new rounded tunnels 18.5 wide with a top pocket (no lens flare needed); cable notch narrowed from X 36..60 to **42.5..55.5** to keep a wall to the tunnels; volume 27888 -> 28735 mm3 (+1.1 g). The sensors are held by the tunnel as before.

## Ballast

| Plate | Where | Retention | Steel 7.85 g | Tungsten 18 g |
| --- | --- | --- | ---: | ---: |
| `ballast_floor` 31 x 17.5 x 3 | under the chassis floor, in the base plate front opening, Z 0..3, Y 4..21.5 | 2 x M3 x 10 countersunk from below into the block | 12.1 | 27.8 |
| `ballast_block` 13 x 17 x 8 | on the floor between the front sensors, Y 9.9..26.9 | the same 2 screws (M3 tapped) | 13.3 | 30.4 |
| 2 x `weight_shim` 4 mm (boost outline) | on top of each weight boost, Z 15..19 | the existing boost screws, 4 mm longer | 23.8 | 54.6 |
| **New total** (C) | | | **49.2** | **112.8** |
| Existing weight boosts (C) | | | 59.4 | - |

Over the drive axle there is no low space (motors and brackets fill it), so there is no rear seat.

Assembly: put the block in from the rear (board and battery out), slide it into the pocket, then fit the screws from below.

## Checks

- Bodies (M): chassis and three ballast parts are each one valid solid. The chassis STL has one non-manifold vertex at a PCB boss / wall tangency; the committed v22 STL has it too.
- Interference of changed bodies against everything (M): chassis / front sensor 0.13 mm3 each side (was 0.4), chassis / line sensor 0.86 each (as before). Ballast, shims, board, battery, plates: **0**. Unchanged part pairs were not re-run.
- Envelope (M): 99.68 x 93.84 mm, inside 100 x 100 (width is set by the side sensors, 0.3 margin).
- Lowest points unchanged: ballast is flush with the base plate underside.

## Mass and centre of mass

Custom volumes M, densities A (steel 7.85, Al 2.70, silicone 1.15, PETG 1.27 solid): **362.2 g** including the 59.4 g boosts (C).

Purchased parts, all **A**: 2 motors 20 g each, battery 40, board 28, 4 opponent sensors 5 each, line sensors 2, servo/gears/flags 14, screws 15, wires 10. Total **P = 169 g**.

| Configuration | Mass g | CoM Y / Z | Load on wheels / front edge g |
| --- | ---: | --- | --- |
| Boosts only | 531 | 44.1 / 11.9 | 332 / 199 |
| Boosts + all new, steel | 580 | 42.6 / 11.9 | 351 / 229 |
| Boosts + all new, tungsten | 644 | 41.0 / 11.8 | 376 / 268 |
| No boosts, floor + block steel | 497 | 43.4 / 11.8 | 307 / 191 |
| No boosts, two shims on the floor in their place (C by hand) | 496 | - | - |

Axle at Y 72; CoM X = 49. **With these assumptions the robot is over 500 g with the boosts fitted.**

Required ballast (boosts + new) = 495 - 302.8 - P = **192 - P** g. Weigh P first:

- P <= 83: boosts plus all new steel is at or below 495; use tungsten for more.
- P 83 to 133: boosts plus part of the new plates.
- P 133 to 192: less than the boosts; remove them and use new plates or shims.
- P > 197: over 500 g with no ballast at all; something else must get lighter.

Traction: a gram at the boost position puts about 54 % on the wheels, a gram in the front seat about 20 to 30 % (C). With a fixed mass budget, keep weight as far back as the boosts and use the front seat only for what is left over, unless you want the front edge heavier.

## Files

- `cad/solidcraft/chassis_v22/chassis_features.py` (native chassis script reused; sensor section replaced), `top_cover_v22/build_v22.py`, `ballast_v22/`
- `cad/solidcraft/assembly_v22/`: `make_front_sensors.py`, `build_v22_assembly.py`, `check_v22.py`, `mass_v22.py`
- `exports/step|stl/v22_{main_chassis,ballast_floor,ballast_block,weight_shim}`
- Rebuild order: `build_v22.py`, `make_front_sensors.py`, `build_v22_assembly.py --out <repo>/PCB/.work/cadv22/asm_v22.step`, then the checks. Needs the untracked `PCB/.work/cadrev/orig.step` and board STEP.
- Ballast seat dimensions are SolidCraft parameters; sensor heading and offset are Python constants (`HEADING`, `LENS_OFFSET`).

![beams](2026-12-22-v22-sensors-ballast-beams-top.png)
![inside](2026-12-22-v22-sensors-ballast-inside-iso.png)
![bottom](2026-12-22-v22-sensors-ballast-bottom.png)
![assembly](2026-12-22-v22-sensors-ballast-assembly-iso.png)
