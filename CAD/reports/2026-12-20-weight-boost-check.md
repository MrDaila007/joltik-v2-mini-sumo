# Weight boost rebuild check

Date: 2026-12-20
Design: `CAD/cad/solidcraft/weight_boost/weight_boost.sc`
Build script: `CAD/cad/solidcraft/weight_boost/weight_boost.json`

## Source

- Assembly body `Fillet2`, component `weight boost_По умолчанию`
- Measured size: 13.500000 × 35.072226115 × 10.000000 mm
- Measured volume: 3787.083217 mm³
- Closed, 18 faces, 2 × Ø2.500 mm through holes

## DXF

`CAD/CUT/weight boostz_2mm.DXF` matches the measured outline 13.500 × 35.072226115 mm, R1 corners, R2.5 notch, and Ø2.500 mm holes. The DXF is mirrored in X relative to the imported body. The file name says 2 mm; the measured solid is 10.000 mm thick. The rebuild follows the solid.

## Rebuild

- Parametric sketch `Profile`, dof 0, 3 profiles
- Named parameters drive width, length, thickness, radii, notch, and holes
- Body `weight_boost`, closed, 18 faces
- Rebuilt size: 13.500000 × 35.072226115 × 10.000000 mm
- Rebuilt volume: 3787.083217 mm³

## Checks

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X | 13.500 mm ± 0.02 | 13.500000 mm | pass |
| Bounding box Y | 35.072226115 mm ± 0.02 | 35.072226115 mm | pass |
| Bounding box Z | 10.000 mm ± 0.02 | 10.000000 mm | pass |
| Plate thickness, ray through origin | 10.000 mm ± 0.02 | top Z 10.000, bottom Z 0.000 | pass |
| Closed body | yes | yes | pass |
| Face count | 18 | 18 | pass |
| Hole count and diameter | 2 × 2.500 mm through | 2 × 2.500 mm, depth 10.000 mm | pass |
| Hole 1 centre, local bbox | 2.500, 4.216898177 mm ± 0.05 | 2.500000, 4.216898058 mm | pass |
| Hole 2 centre, local bbox | 9.500, 31.072226115 mm ± 0.05 | 9.500000, 31.072226058 mm | pass |
| Outer corner radius | 1.000 mm ± 0.02 | 1.000000 mm | pass |
| Notch inner radius | 2.500 mm ± 0.02 | 2.500000 mm | pass |
| Notch inner wall X, local bbox | 9.278684108 mm ± 0.05 | 9.278684108 mm | pass |
| Volume against source | 3787.083217 mm³ ± 1.0 | 3787.083217 mm³ | pass |
| Sketch degrees of freedom | 0 | 0 | pass |
| Parameter rebuild, thickness 12 mm | bbox Z 12 mm, volume × 1.2 | Z 12.000 mm, volume 4544.499860 mm³ | pass |

Thinnest ray on the rebuilt body is 1.250 mm, from the lower hole wall to the left face, matching the source.

## Views

- `CAD/reports/2026-12-20-weight-boost-iso.png`
- `CAD/reports/2026-12-20-weight-boost-top.png`

## Remaining

No geometry check failed. The weight boost is steel. Grade and density are not stated, so mass is not claimed.
