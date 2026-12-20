# Motor bracket design before modeling

Date: 2026-12-20
Status: rebuilt and checked

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`
- Body: `Скругление3`, component `Motor bracket_По умолчанию`
- The assembly places this body twice. One parametric part is rebuilt.
- Second placement: `Скругление3 (Joltik2.0 Assembly:1/Motor bracket_По умолчанию:2)`, same size and volume, 30.000 mm away in X.
- Mesh reference only: `CAD/STL/Motor bracket.STL`
- SolidWorks file `CAD/SolidWorks/Motor bracket.SLDPRT` was not opened.
- Original archive files stay read-only. The rebuilt part goes to `CAD/cad/solidcraft/motor_bracket/`.

## Measured size

Values below were measured from the imported STEP body `Скругление3`. They are not datasheet numbers.

| Item | Measured |
| --- | --- |
| Bounding box | 20.000000 × 30.567322 × 15.000000 mm |
| Volume | 2971.337259 mm³ |
| Faces | 92 logical, 108 kernel |
| Closed solid | yes |
| Flange thickness | 3.000 mm |
| Wall | 2.950 mm |
| Overall height | 15.000 mm |
| Through holes | 4 × Ø2.500 mm |

Local origin for these measurements is the minimum corner of the source bounding box. +X is the 20 mm motor-axis direction, +Y is the 30.567 mm span, +Z is up from the mounting face.

## Coordinate system for the rebuild

- Origin: minimum corner of the 20.000 × 30.567 mm mounting footprint, on the bottom face
- +X: along the 20 mm width, parallel to the motor axis
- +Y: along the 30.567 mm span
- +Z: up from the mounting plane
- Mounting plane: XY, bottom face on Z = 0

## Process and material

- Process: 3D print. `CAD/STL/Motor bracket.STL` is a mesh of this part. No cut file for this bracket is in `CAD/CUT/`.
- Material: PETG. See `journal/decisions/2026-12-20-part-materials.md`. Density is not stated, so mass is not claimed.

## Critical mates

- Four through holes, diameter 2.500 mm, through the 3.000 mm flanges
- Motor cradle: two intersecting bores of radius 8.066667 mm, centres 0.633333 mm apart, axis height 6.000 mm
- Outer cradle radius 11.016667 mm
- Inner ceiling at Z = 12.050 mm, sharp against the bore
- Flat outer top at Z = 15.000 mm
- Profile and side-outline rounds measured as R1.000 mm
- Top hole-edge rounds measured as R0.200 mm. The source hole cylinders run to the bottom face.

Hole centres in rebuild coordinates, millimetres:

| X | Y |
| ---: | ---: |
| 3.250000 | 2.375633 |
| 3.250000 | 28.191689 |
| 16.750000 | 2.375633 |
| 16.750000 | 28.191689 |

Cradle centres in rebuild coordinates, millimetres:

| Centre | Y | Z |
| --- | ---: | ---: |
| Left bore / right outer | 15.600328 | 6.000 |
| Right bore / left outer | 14.966994 | 6.000 |

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X | 20.000 mm | 0.02 mm |
| Bounding box Y | 30.567 mm | 0.02 mm |
| Bounding box Z | 15.000 mm | 0.02 mm |
| Hole count and diameter | 4 × 2.500 mm through | 0.02 mm |
| Hole centres | table above | 0.05 mm |
| Closed body | yes | — |
| Volume against STEP | 2971.337 mm³ | 5.0 mm³ |
| Bore radius | 8.067 mm | 0.02 mm |

Volume is a comparison with the source solid, not a design driver.
