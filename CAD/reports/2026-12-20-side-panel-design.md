# Side panel design before modeling

Date: 2026-12-20
Status: measured, then rebuilt as `CAD/cad/solidcraft/side_panel/side_panel.sc`

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`, imported from `CAD/STEP/Joltik2.0 Assembly.STEP`
- Body: `Cut-Extrude1`, component `Side panel_По умолчанию`
- Second placement: `Cut-Extrude1 (Joltik2.0 Assembly:1/Side panel_По умолчанию:2)`, same size and volume
- Cut file: `CAD/CUT/Side_weight_boost_top_panel_1mm.DXF`. The first side-panel outline in that drawing matches the measured body. The drawing also holds the opposite side panel, weight-boost plates, and the top panel; only the matching side-panel contour is used as a cross-check.
- The original archive stays read-only. The rebuilt part goes to `CAD/cad/solidcraft/side_panel/`.

## Measured size

Values below are measured from the imported STEP body `Cut-Extrude1`. They are not datasheet numbers.

| Item | Measured |
| --- | --- |
| Bounding box in assembly axes | 1.000000 × 56.432678 × 24.007181 mm |
| Thickness | 1.000000 mm, along assembly X |
| Volume | 937.365780 mm³ |
| Face area of one large side | 937.365780 mm² |
| Logical faces | 20 (12 plane, 8 cylinder) |
| Through holes | 2 × Ø3.000 mm |
| Closed solid | yes |
| 2D material area | 937.365780 mm² |

Assembly bounding box of `Cut-Extrude1`:

- min `[718.1123884806151, -1313.0406123542286, 859.9513484484111]`
- max `[719.1123884806151, -1256.6079341470356, 883.9585297211592]`

The earlier estimate of about 1 × 56.4 × 24.0 mm, 20 faces, and 937.37 mm³ matches this measurement.

Local outline origin for the measurements is the lower-left corner of the bounding box: assembly min Y and min Z. Local +X follows assembly +Y along the 56.433 mm edge. Local +Y follows assembly +Z along the 24.007 mm edge.

## Coordinate system for the rebuild

- Origin: lower-left corner of the 56.432678 × 24.007181 mm bounding box, on the bottom face
- +X: along the 56.432678 mm length
- +Y: along the 24.007181 mm height
- +Z: through the 1.000 mm thickness
- Mounting plane: XY, bottom face on Z = 0
- One parametric part only. The assembly places this panel twice; the second placement is not rebuilt.

Outer corners in local millimetres:

| Corner | X | Y |
| --- | ---: | ---: |
| Bottom left | 0.000000 | 0.000000 |
| Bottom right | 56.432678 | 0.000000 |
| Top right | 56.432678 | 24.007181 |
| Top of diagonal | 13.860553 | 24.007181 |

The left edge is a straight diagonal. Its length is 27.721105 mm. The top straight edge is 42.572126 mm.

## Process and material

- Process: 1 mm sheet cut. Thickness measures 1.000 mm. The related cut drawing is named `Side_weight_boost_top_panel_1mm.DXF` and lives in `CAD/CUT/`.
- Material: steel. See `journal/decisions/2026-12-20-part-materials.md`. Grade and density are not stated, so mass is not claimed.

## Critical mates

- Two through holes, diameter 3.000 mm, axes along the thickness
- Outer profile sits on the chassis side body `Cut-Extrude10`
- Inner window with R1.200 mm corner arcs and a 10.000 mm × 0.200 mm bottom notch
- The same panel is used on the left and right of the robot

Hole centres in local bounding-box coordinates, millimetres:

| X | Y |
| ---: | ---: |
| 28.603875 | 17.500000 |
| 40.432678 | 17.500000 |

Inner cutout, local millimetres, measured from the source edges:

| Item | Measured |
| --- | --- |
| Left wall X | 24.906678 |
| Right wall X | 43.462678 |
| Top Y | 14.714000 |
| Bottom straight Y | 2.000000 |
| Notch floor Y | 1.800000 |
| Notch width | 10.000000 |
| Notch X span | 29.432678 to 39.432678 |
| Corner radius | 1.200000 |

The source corner arcs are R1.200 mm and are not all exact 90° tangent fillets. The rebuild keeps the measured arc centres and endpoints so the volume stays with the source solid.

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X | 56.432678 mm | 0.02 mm |
| Bounding box Y | 24.007181 mm | 0.02 mm |
| Bounding box Z / thickness | 1.000000 mm | 0.02 mm |
| Hole count and diameter | 2 × 3.000 mm through | 0.02 mm |
| Hole centres | table above | 0.05 mm |
| Inner cutout walls and notch | table above | 0.05 mm |
| Closed body | yes | — |
| Volume against STEP | 937.365780 mm³ | 0.10 mm³ |
| Sketch degrees of freedom | 0 | — |

Volume is a comparison with the source solid, not a design driver.

## Rebuild

- Design: `CAD/cad/solidcraft/side_panel/side_panel.sc`
- Build script: `CAD/cad/solidcraft/side_panel/build.json`
- Sketch `SidePanelProfile`, dof 0, 4 profiles, extrude `SidePanel`, body `side_panel`
- Rebuilt size: 56.432678207193 × 24.007181272748 × 1.000000 mm
- Rebuilt volume: 937.365780 mm³
- Check report: `CAD/reports/2026-12-20-side-panel-check.md`
