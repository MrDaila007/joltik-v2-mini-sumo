# Top plate design before modeling

Date: 2026-12-20
Status: measured, rebuilt, checks passed

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`, imported from `CAD/STEP/Joltik2.0 Assembly.STEP`
- Body: `Вырез-Вытянуть3` (task text `Вырез-Вытянут3`), component `верхняя пластина_По умолчанию`
- Occurrence: `верхняя пластина_По умолчанию:1`
- Related archive files, read only: `CAD/STEP/верхняя пластина_По умолчанию.m3d`, `CAD/SolidWorks/Top cover.SLDPRT`
- No matching DXF for this plate is in `CAD/CUT/`
- The original archive stays read-only. The rebuilt part goes to `CAD/cad/solidcraft/top_plate/`

Measured with `solidcraft-cli eval` and `inspect.holes` / `model.faces` / `model.edges` on the assembly. The assembly was not saved.

## Measured size

Values below are measured from the imported STEP body. They are not datasheet numbers.

| Item | Measured |
| --- | --- |
| Bounding box | 96.000000 × 72.609933 × 1.000000 mm |
| Thickness | 1.000000 mm |
| Volume | 3410.851657 mm³ |
| Top face area | 3410.8517 mm² |
| Logical faces | 78 |
| Kernel faces | 92 |
| Through holes | 10 × Ø3.000000 mm |
| Closed solid | yes |
| Centre of mass, local | (48.071727, 40.341826, 0.500000) mm |

World bounding box of the source body:

- min (622.112388, -1299.167621, 883.951348) mm
- max (718.112388, -1226.557689, 884.951348) mm

Local origin for the measurements is the lower-left corner of that bounding box, on the bottom face. X along the 96 mm edge, Y along the 72.610 mm edge.

The imported body uses SolidCraft material `Default` at 1.29 g/cm³. That is not a stated plate material. Mass is not claimed.

## Coordinate system for the rebuild

- Origin: lower-left corner of the 96.000 × 72.610 mm bounding box, on the bottom face
- +X: along the 96 mm width, toward the right side panel
- +Y: along the 72.610 mm depth, toward the rear / servo end
- +Z: through the 1 mm thickness
- Mounting plane: XY, bottom face on Z = 0

The outline is not left-right symmetric. The small rounded slot sits left of the plate centre.

## Process and material

- Process: 1.000 mm sheet cut. Thickness is the measured Z size. No DXF cut file for this plate is in the archive.
- Material: steel. See `journal/decisions/2026-12-20-part-materials.md`. Grade and density are not stated, so mass is not claimed.

## Critical mates

The plate sits on the 1 mm side panels. Its X span is inset 1.000 mm from the base plate on each side. Ten Ø3.000 mm through holes line up with holes in neighbouring bodies:

| Local X | Local Y | Stack under the plate |
| ---: | ---: | --- |
| 4.000000 | 2.483416 | `Cut-Extrude10` (`Main_1_По умолчанию`) |
| 4.000000 | 35.538721 | `Cut-Extrude10` (`Main_1_По умолчанию`) |
| 92.000000 | 2.483416 | `Cut-Extrude10` (`Main_1_По умолчанию`) |
| 92.000000 | 35.538721 | `Cut-Extrude10` (`Main_1_По умолчанию`) |
| 26.602865 | 49.709933 | `Cut-Extrude2` (`Servo mount_По умолчанию`) |
| 26.602865 | 70.109933 | `Cut-Extrude2` and `Fillet5` (`Charger_port_По умолчанию`) |
| 70.502865 | 49.709933 | `Cut-Extrude2` (`Servo mount_По умолчанию`) |
| 70.502865 | 70.109933 | `Cut-Extrude2` and `Fillet5` (`Charger_port_По умолчанию`) |
| 39.500000 | 70.109933 | `Fillet5` (`Charger_port_По умолчанию`) |
| 56.500000 | 70.109933 | `Fillet5` (`Charger_port_По умолчанию`) |

Other openings, measured from the top-face loops:

- One connected inner opening with R3 corners, side notches, and two R1.5 ears centred at (21.500000, 44.565799) and (74.500000, 44.565799). Those ears line up with Ø3 holes in `Fillet5`.
- One rounded slot, 8.000000 × 3.000000 mm, R1 corners, from X 32.752688 to 40.752688 and Y 51.550547 to 54.550547
- Outer side scoops: R10 arcs about (11.500000, 53.559687), (11.500000, 59.093348), (84.500000, 53.559687), (84.500000, 59.093348)
- Outer corner radii: R1.000000 at the rear steps and top corners

Hole diameter 3.000 mm is the measured cylinder diameter. Fastener size is not stated.

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X | 96.000 mm | 0.02 mm |
| Bounding box Y | 72.610 mm | 0.02 mm |
| Bounding box Z / thickness | 1.000 mm | 0.02 mm |
| Hole count and diameter | 10 × 3.000 mm through | 0.02 mm |
| Hole centres | table above | 0.05 mm |
| Closed body | yes | — |
| Volume against STEP | 3410.852 mm³ | 1.0 mm³ |
| Logical face count | 78 | — |
| Sketch degrees of freedom | 0 | — |

Volume is a comparison with the source solid, not a design driver.

## Rebuild

- Design: `CAD/cad/solidcraft/top_plate/top_plate.sc`
- Build script: `CAD/cad/solidcraft/top_plate/build_top_plate.py`
- Command script: `CAD/cad/solidcraft/top_plate/top_plate.json`
- Measured loops: `CAD/cad/solidcraft/top_plate/measured_loops.json`
- Body `top_plate`, sketch `TopPlateSketch`, extrude `TopPlate`
- Named parameters drive the measured stations, thickness, and hole diameter
- Sketch dof 0, 13 profiles, solved

## Check results

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X | 96.000 mm | 96.000000 mm | pass |
| Bounding box Y | 72.610 mm | 72.609933 mm | pass |
| Thickness | 1.000 mm | 1.000000 mm | pass |
| Closed holes | 10 × Ø3.000 mm through | 10 × Ø3.000000 mm through | pass |
| Hole centres | source table | max centre error 0.000000 mm | pass |
| Closed body | yes | yes | pass |
| Volume | 3410.852 mm³ | 3410.851683 mm³ | pass |
| Logical faces | 78 | 78 | pass |
| Sketch dof | 0 | 0 | pass |

`inspect.holes` on the rebuilt body also tags the two R1.5 opening ears at (21.500000, 44.565799) and (74.500000, 44.565799). Those ears are partial cylinders, area 6.8699 mm² plus a 0.1137 mm² fragment, the same opening geometry as the source. They are not closed holes.

A thickness parameter change to 1.2 mm rebuilt to Z = 1.200 mm and volume 4093.022 mm³. The saved design remains at the measured 1.000 mm thickness.
