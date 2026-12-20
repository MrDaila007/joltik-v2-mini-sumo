# Weight boost design before modeling

Date: 2026-12-20
Status: measured, then rebuilt as `CAD/cad/solidcraft/weight_boost/weight_boost.sc`

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`
- Body: `Fillet2`, component `weight boost_По умолчанию`
- The assembly places this part twice. One parametric part will be rebuilt.
- Second placement: `Fillet2 (Joltik2.0 Assembly:1/weight boost_По умолчанию:2)`, same size and volume.
- Related cut file: `CAD/CUT/weight boostz_2mm.DXF`
- The original archive stays read-only. The rebuilt part goes to `CAD/cad/solidcraft/weight_boost/`.

## Measured size

Values below were measured with `solidcraft-cli eval` on the assembly, then `model.faces`, `model.edges`, and `inspect.holes` on body `Fillet2`. They are not taken from the earlier estimate.

| Item | Measured |
| --- | --- |
| Bounding box | 13.500000 × 35.072226115 × 10.000000 mm |
| Thickness (Z) | 10.000 mm |
| Volume | 3787.083217 mm³ |
| Top / bottom face area | 378.708322 mm² |
| Faces / edges / vertices | 18 / 46 / 32 |
| Face types | 10 planes, 8 cylinders |
| Through holes | 2 × Ø2.500 mm, depth 10.000 mm |
| Outer corner radius | 1.000 mm |
| Notch inner radius | 2.500 mm |
| Closed solid | yes |
| Centre of mass, local from bbox min | 5.728298, 18.135467, 5.000000 mm |

World bbox of the first placement: min `[695.612388481, -1293.680160262, 861.837348448]`, max `[709.112388481, -1258.607934147, 871.837348448]`.

Local outline origin for the table below is the lower-left corner of that bounding box, +X along the 13.500 mm edge, +Y along the 35.072226115 mm edge, +Z through the thickness.

The earlier estimate of about 13.5 × 35.1 × 10 mm, 18 faces, volume about 3787.08 mm³ matches the measured body. The Y size is 35.072226115 mm, not 35.1 mm.

## DXF comparison

`CAD/CUT/weight boostz_2mm.DXF` contains six copies of one outline. One copy measures 13.500000 × 35.072226115 mm, with R1 outer corners, R2.5 notch corners, notch depth 4.221315892 mm, and two Ø2.500 mm holes.

The DXF outline matches the measured solid in size, radii, hole diameter, and Y hole positions. The DXF is mirrored in X relative to the imported body when both use a bbox-min origin. The rebuild follows the measured solid.

The DXF file name says 2 mm. The measured solid is 10.000 mm thick. Thickness is taken from the solid.

## Profile, local bbox coordinates

| Feature | Measured |
| --- | --- |
| Width | 13.500 mm |
| Length | 35.072226115 mm |
| Outer corner radius | 1.000 mm |
| Notch side | +X (right) |
| Notch depth from right edge | 4.221315892 mm |
| Notch inner wall X | 9.278684108 mm |
| Notch Y from bottom | 4.546226115 mm to 25.102226115 mm |
| Notch inner corner radius | 2.500 mm |
| Hole 1 centre | X 2.500 mm, Y 4.216898177 mm, Ø2.500 mm through |
| Hole 2 centre | X 9.500 mm, Y 31.072226115 mm, Ø2.500 mm through |

Hole 2 sits 4.000 mm from the top edge and 4.000 mm from the right edge. Hole 1 sits 2.500 mm from the left edge.

Thinnest ray thickness on the source body is 1.250 mm, from the lower hole wall to the left outer face. Plate thickness remains 10.000 mm.

## Coordinate system for the rebuild

- Origin: centre of the 13.500 × 35.072226115 mm bounding box, on the bottom face
- +X: along the 13.500 mm width, toward the notch
- +Y: along the 35.072226115 mm length
- +Z: through the 10.000 mm thickness
- Mounting plane: XY, bottom face on Z = 0

## Process and material

- Process: cut profile matching a DXF in `CAD/CUT/`, solid thickness 10.000 mm. The archive does not say whether that thickness is one piece or a stack.
- Material: steel. See `journal/decisions/2026-12-20-part-materials.md`. Grade and density are not stated, so mass is not claimed.

## Critical mates

- Two through holes, diameter 2.500 mm, at the centres above
- Outer profile 13.500 × 35.072226115 mm with R1 corners
- Right-side notch, depth 4.221315892 mm, R2.5 inner corners
- Nearby assembly bodies include the base plate, motor bracket, wheel, and side sensors. Hole centres and the notch are the locating features kept from the source.

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X | 13.500 mm | 0.02 mm |
| Bounding box Y | 35.072226115 mm | 0.02 mm |
| Bounding box Z / plate thickness | 10.000 mm | 0.02 mm |
| Hole count and diameter | 2 × 2.500 mm through | 0.02 mm |
| Hole 1 centre, local bbox | 2.500, 4.216898177 mm | 0.05 mm |
| Hole 2 centre, local bbox | 9.500, 31.072226115 mm | 0.05 mm |
| Outer corner radius | 1.000 mm | 0.02 mm |
| Notch inner radius | 2.500 mm | 0.02 mm |
| Notch inner wall X, local bbox | 9.278684108 mm | 0.05 mm |
| Closed body | yes | — |
| Volume against source | 3787.083217 mm³ | 1.0 mm³ |
| Sketch degrees of freedom | 0 | — |

Volume is a comparison with the source solid, not a design driver.
