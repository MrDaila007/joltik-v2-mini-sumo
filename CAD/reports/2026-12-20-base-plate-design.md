# Base plate design before modeling

Date: 2026-12-20
Status: rebuilt and checked

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`, imported from `CAD/STEP/Joltik2.0 Assembly.STEP`
- Body: `Бобышка-Вытянуть1`, component `Base plate_По умолчанию`
- Cut file: `CAD/CUT/Base plate_3mm.DXF`
- The original archive stays read-only. The rebuilt part goes to `CAD/cad/solidcraft/`.

## Measured size

Values below are measured from the imported STEP body and checked against the DXF outline. They are not datasheet numbers.

| Item | Measured |
| --- | --- |
| Bounding box | 98.000 × 87.328218 × 3.000 mm |
| Thickness | 3.000 mm |
| Volume | 18434.516 mm³ |
| Top face area | 6144.839 mm² |
| Through holes | 12 × Ø2.500 mm |
| Closed solid | yes |

Local outline origin for the measurements is the lower-left corner of the bounding box, X along the 98 mm edge, Y along the 87.328 mm edge.

## Coordinate system for the rebuild

- Origin: centre of the 98.000 × 87.328 mm bounding box, on the bottom face
- +X: along the 98 mm width
- +Y: toward the stepped top
- +Z: through the thickness
- Mounting plane: XY, bottom face on Z = 0

## Process and material

- Process: 3 mm sheet cut. The cut file is named `Base plate_3mm.DXF` and lives in `CAD/CUT/`.
- Material: steel. See `journal/decisions/2026-12-20-part-materials.md`. Grade and density are not stated, so mass is not claimed.

## Critical mates

- 12 through holes, diameter 2.500 mm
- Outer profile: 98 mm wide base, stepped shoulders, R1 shoulder corners, R4 top corners
- Four internal cutouts: two side windows, one chamfered centre opening, one top window

Hole centres in local bounding-box coordinates, millimetres:

| X | Y |
| ---: | ---: |
| 14.000 | 51.294558 |
| 21.000 | 24.439230 |
| 27.250 | 59.136529 |
| 27.250 | 84.952586 |
| 40.750 | 59.136529 |
| 40.750 | 84.952586 |
| 57.250 | 59.136529 |
| 57.250 | 84.952586 |
| 70.750 | 59.136529 |
| 70.750 | 84.952586 |
| 77.000 | 24.439230 |
| 84.000 | 51.294558 |

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X | 98.000 mm | 0.02 mm |
| Bounding box Y | 87.328218 mm | 0.02 mm |
| Bounding box Z | 3.000 mm | 0.02 mm |
| Hole count and diameter | 12 × 2.500 mm through | 0.02 mm |
| Hole centres | table above | 0.05 mm |
| Closed body | yes | — |
| Volume against STEP | 18434.516 mm³ | 1.0 mm³ |
| Sketch degrees of freedom | 0 | — |

Volume is a comparison with the source solid, not a design driver.

## Rebuild result

Finished design: `CAD/cad/solidcraft/base_plate/base_plate.sc`.
The original assembly and the cut file were left unchanged.

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X | 98.000 mm | 98.000 mm | pass |
| Bounding box Y | 87.328218 mm | 87.328218 mm | pass |
| Bounding box Z | 3.000 mm | 3.000 mm | pass |
| Hole count and diameter | 12 × 2.500 mm through | 12 × 2.500 mm through | pass |
| Hole centres | table above, within 0.05 mm | matched within 0.01 mm | pass |
| Closed body, face count | closed, 48 faces | closed, 48 faces | pass |
| Volume against STEP | 18434.516 mm³ | 18434.516 mm³ | pass |
| Sketch degrees of freedom | 0 | 0 | pass |
| Thickness parameter T = 4 mm | height 4.000 mm | 4.000 mm | pass |
| Width parameter L = 100 mm | width 100.000 mm | 100.000 mm | pass |

Changing `L` moves the outer width. Hole centres stay at their current coordinates from the origin.

Pictures: `CAD/reports/2026-12-20-base-plate-iso.png`, `CAD/reports/2026-12-20-base-plate-top.png`.
