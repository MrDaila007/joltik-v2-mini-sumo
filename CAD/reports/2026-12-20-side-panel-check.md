# Side panel rebuild check

Date: 2026-12-20
Design: `CAD/cad/solidcraft/side_panel/side_panel.sc`
Build script: `CAD/cad/solidcraft/side_panel/build.json`

## Source

- Assembly body `Cut-Extrude1`, component `Side panel_По умолчанию`
- Measured size: 1.000000 × 56.432678207193 × 24.007181272748 mm
- Measured volume: 937.365780 mm³
- Closed, 20 faces, 2 × Ø3.000 mm through holes
- Second placement has the same size and volume and was not rebuilt

## DXF

`CAD/CUT/Side_weight_boost_top_panel_1mm.DXF` first side-panel outline matches the measured body: 56.432678 × 24.007181 mm, Ø3.000 mm holes, cutout walls, 10.000 mm × 0.200 mm notch, and R1.200 mm corner centres. The drawing also holds the opposite side panel and other 1 mm parts.

## Rebuild

- Parametric sketch `SidePanelProfile`, dof 0, 4 profiles
- Named parameters drive length, height, thickness, holes, cutout, notch, and the measured arc joints
- Body `side_panel`, closed, 20 faces
- Rebuilt size: 56.432678207193 × 24.007181272748 × 1.000000 mm
- Rebuilt volume: 937.365780 mm³
- The source STEP split the right-hand R1.200 mm arcs into a main arc and a 0.14 mm leftover on the same circle. The rebuild uses one arc per corner, matching the DXF. Volume still matches the source.

## Checks

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X | 56.432678 mm ± 0.02 | 56.432678207193 mm | pass |
| Bounding box Y | 24.007181 mm ± 0.02 | 24.007181272748 mm | pass |
| Bounding box Z / thickness | 1.000000 mm ± 0.02 | 1.000000 mm | pass |
| Plate thickness, ray | 1.000 mm ± 0.02 | thinnest 1.000 mm | pass |
| Closed body | yes | yes | pass |
| Face count | 20 | 20 | pass |
| Hole count and diameter | 2 × 3.000 mm through | 2 × 3.000 mm, depth 1.000 mm | pass |
| Hole 1 centre | 28.603875, 17.500000 mm ± 0.05 | 28.603874545934, 17.500000 mm | pass |
| Hole 2 centre | 40.432678, 17.500000 mm ± 0.05 | 40.432678207193, 17.500000 mm | pass |
| Cutout left wall X | 24.906678 mm ± 0.05 | 24.906678207193 mm | pass |
| Cutout right wall X | 43.462678 mm ± 0.05 | 43.462678207193 mm | pass |
| Cutout top Y | 14.714 mm ± 0.05 | 14.714000 mm | pass |
| Cutout bottom Y | 2.000 mm ± 0.05 | 2.000000 mm | pass |
| Notch floor Y | 1.800 mm ± 0.05 | 1.800000 mm | pass |
| Notch X span | 29.432678 to 39.432678 mm ± 0.05 | 29.432678207193 to 39.432678207193 mm | pass |
| Corner radius | 1.200 mm ± 0.02 | 1.200000 mm | pass |
| Volume against source | 937.365780 mm³ ± 0.10 | 937.365780 mm³ | pass |
| Sketch degrees of freedom | 0 | 0 | pass |
| Parameter rebuild, thickness 1.2 mm | bbox Z 1.2 mm, volume × 1.2 | Z 1.200 mm, volume 1124.838936 mm³ | pass |

## Views

- `CAD/reports/2026-12-20-side-panel-iso.png`
- `CAD/reports/2026-12-20-side-panel-top.png`

## Remaining

No geometry check failed. The side panel is steel. Grade and density are not stated, so mass is not claimed.
