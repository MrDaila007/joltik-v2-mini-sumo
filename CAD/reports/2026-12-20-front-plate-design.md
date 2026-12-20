# Front plate design before modeling

Date: 2026-12-20
Status: measured, rebuilt, checks passed

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`, imported from `CAD/STEP/Joltik2.0 Assembly.STEP`
- Body: `Boss-Extrude1`, component `Front plate_По умолчанию`
- Cut file: `CAD/CUT/Front_plate_9-20mm_motor_spacer_1mm.DXF`
- The original archive stays read-only. The rebuilt part goes to `CAD/cad/solidcraft/front_plate/`.

## Measured size

Values below are measured from the imported STEP body with `solidcraft-cli eval`. They are not datasheet numbers.

| Item | Measured |
| --- | --- |
| World bounding box | 98.000 × 23.544 × 39.779 mm |
| In-plane size | 98.000 × 45.356 mm |
| Thickness | 1.000 mm |
| Volume | 3693.036 mm³ |
| Faces | 33 |
| Through holes | 2 × Ø3.000 mm |
| Closed solid | yes |
| Tilt in the assembly | 30° from vertical, 60° from the XY plane |

World bounding box of the source body:

- min: 621.112, −1317.402, 853.896 mm
- max: 719.112, −1293.859, 893.676 mm

The plate is a flat 1 mm sheet. The world box is larger than the thickness because the plate is mounted at 30° to vertical.

## Cut file match

`CAD/CUT/Front_plate_9-20mm_motor_spacer_1mm.DXF` holds three 98 mm outlines, 47.356 mm, 48.356 mm and 58.356 mm tall, plus two motor spacers.

The 47.356 mm outline matches this body after a 2.000 mm trim from the DXF bottom:

- Window edge lengths match the 3D body: 18.591 mm, 12.217 mm, 20.823 mm, 12.379 mm, 5.824 mm, 5.794 mm
- Window vertices match the projected 3D vertices within 0.001 mm
- The two Ø3 mm holes sit at the DXF R1.5 arc centres, shifted by the same 2.000 mm
- The 3D plate height is 45.356 mm, equal to 47.356 − 2.000 mm
- Each window opens into the neighbouring Ø3 mm hole. The DXF R1.5 arc is the long hole wall. The 3D body closes each window on the complementary short arc of that same circle.

The rebuild uses the measured 3D body. Window curves come from that matching DXF outline, shifted onto the 3D plate, and each window loop is closed with that short hole arc.

The source body has no solid lettering. The assembly view shows `JOLTIK 2.0` on the plate, but the body has 33 faces and a uniform 1.000 mm thickness, so the lettering is not a cut in this solid.

## Coordinate system for the rebuild

Local plate coordinates, used for the sketch:

- Origin: lower-left corner of the 98.000 × 45.356 mm plate, on the back face
- +X: along the 98 mm width
- +Y: along the 45.356 mm height, from the lower edge toward the upper edge
- +Z: through the 1.000 mm thickness
- Mounting plane: the plate plane, later turned 60° about X so the world bounding box matches the assembly body

Hole centres in local plate coordinates, millimetres:

| X | Y |
| ---: | ---: |
| 13.000 | 21.992 |
| 85.000 | 21.992 |

## Process and material

- Process: 1 mm sheet cut. Thickness is measured as 1.000 mm, and the related cut file is named `..._1mm.DXF`.
- Material: steel. See `journal/decisions/2026-12-20-part-materials.md`. Grade and density are not stated, so mass is not claimed.

## Critical mates

- 2 through holes, diameter 3.000 mm, for the front fasteners
- Two sensor windows with the measured outline above
- Plate width 98.000 mm, matching the base plate width
- Mounting tilt 30° from vertical in the assembly

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Local size X | 98.000 mm | 0.02 mm |
| Local size Y | 45.356 mm | 0.02 mm |
| Thickness | 1.000 mm | 0.02 mm |
| World bbox after 60° turn | 98.000 × 23.544 × 39.779 mm | 0.05 mm |
| Hole count and diameter | 2 × 3.000 mm through | 0.02 mm |
| Hole centres, local | (13.000, 21.992), (85.000, 21.992) | 0.05 mm |
| Window count | 2 | — |
| Closed body | yes | — |
| Volume against STEP | 3693.036 mm³ | 1.0 mm³ |
| Sketch degrees of freedom | 0 | — |

Volume is a comparison with the source solid, not a design driver.

## Rebuild

- Design: `CAD/cad/solidcraft/front_plate/front_plate.sc`
- Build script: `CAD/cad/solidcraft/front_plate/build_front_plate.py`
- Command script: `CAD/cad/solidcraft/front_plate/front_plate.json`
- Body `front_plate`
- Sketches `plate_outline`, `sensor_windows`, `mount_holes`, all dof 0
- Features: blank extrude, window cut, hole cut, 60° turn about X

## Check results

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Local size X | 98.000 mm | 98.000 mm | pass |
| Local size Y | 45.356 mm | 45.355844 mm | pass |
| Thickness | 1.000 mm | 1.000 mm | pass |
| World bbox after 60° turn | 98.000 × 23.544 × 39.779 mm | 98.000 × 23.544 × 39.779 mm | pass |
| Hole count and diameter | 2 × 3.000 mm through | 2 × 3.000 mm through, depth 1.000 mm | pass |
| Hole centres, local | (13.000, 21.992), (85.000, 21.992) | (13.000, 21.992), (85.000, 21.992) | pass |
| Window count | 2 | 2 | pass |
| Closed body | yes | yes | pass |
| Volume against STEP | 3693.036 mm³ | 3693.036 mm³ | pass |
| Sketch degrees of freedom | 0 | 0 on all three sketches | pass |

The rebuilt logical face count is 31 against 33 on the imported body. The kernel splits the merged hole walls differently. Volume, holes, window edges, and the closed solid match.
