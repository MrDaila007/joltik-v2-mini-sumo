# Joltik logo design before modeling

Date: 2026-12-20
Status: rebuilt and checked — all checks passed

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`
- Component: `Joltik_logo` (`Joltik_logo:1`)
- Body: `Boss-Extrude3 (2)` (single closed shell, 113 planar faces, 300 straight edges, 200 vertices)
- Mesh reference (read-only): `CAD/STL/Joltik_logo.STL` (binary STL, 996 triangles, bbox `98.000 × 15.000 × 1.000 mm`)
- Original archive files stay read-only. `CAD/Joltik2.0 Assembly.sc` is not modified.
- Output directory: `CAD/cad/solidcraft/joltik_logo/`

## Measured size

Values below were measured from `Boss-Extrude3 (2)` in `CAD/Joltik2.0 Assembly.sc` via `solidcraft-cli exec` (`model.faces`, `model.edges`) and `solidcraft-cli eval`. They are not datasheet numbers.

| Item | Measured |
| --- | --- |
| World bounding box | `98.000000 × 8.366025 × 13.490381 mm` |
| World bbox min | `[621.112388, -1303.090595, 880.685284]` mm |
| World bbox max | `[719.112388, -1294.724569, 894.175665]` mm |
| Flat local bounding box | `98.000000 × 15.000000 × 1.000000 mm` |
| Backing thickness (floor under text) | `0.500000 mm` |
| Pocket recess depth (`JOLTIK 2.0`) | `0.500000 mm` |
| Volume | `1334.921012 mm³` |
| Surface area | `3311.237839 mm²` |
| Local center of mass | `(49.090247, 7.507735, 0.474703)` mm |
| Faces | `113` planar (1 back, 1 front, 4 outer sides, 11 pocket floors, 96 pocket walls) |
| Edges / vertices | `300` straight edges / `200` vertices (max midpoint linearity error `< 3e-13 mm`) |
| Closed solid | yes (1 shell) |

### Assembly tilt and alignment

In `CAD/Joltik2.0 Assembly.sc`, the nameplate is tilted to match `Front plate` (`Boss-Extrude1`), 30° from vertical (60° from the XY plane):

- Local `+X` = world `[1, 0, 0]`
- Local `+Y` = world `[0, 0.5, 0.866025]` (upward along the front ramp)
- Local `+Z` = world `[0, -0.866025, 0.5]` (outward normal of the front face, opposite back face normal `[0, 0.866025, -0.5]`)
- Transform row pair from prompt: `[0, 0.866025, -0.5]` (back face normal / `-Z_local`), `[0, 0.5, 0.866025]` (`+Y_local`).
- Back face sits flush on the front face of `Boss-Extrude1` at plane offset `w = 1568.102201 mm` and aligns with the front plate's top edge (`v = 126.5835 mm`).

### Character pockets (`JOLTIK 2.0`)

All 11 characters/segments are simple closed planar polygonal loops recessed `0.500 mm` into the front face (`z = 1.000 mm` down to `z = 0.500 mm`). There are no inner islands: `O` and `0` are each split into separate top and bottom pockets.

| Loop | Vertices | Floor area (mm²) | Min edge (mm) | X span (mm) | Y span (mm) |
| --- | ---: | ---: | ---: | --- | --- |
| `J` | 11 | 32.2777 | 1.2421 | 20.1053 .. 25.6842 | 3.5000 .. 11.5000 |
| `O_bottom` | 9 | 20.5137 | 1.0526 | 26.7368 .. 32.8421 | 3.5000 .. 7.3553 |
| `O_top` | 9 | 19.2284 | 1.0526 | 26.7368 .. 32.8421 | 7.8553 .. 11.5000 |
| `L` | 6 | 25.7829 | 2.0000 | 33.8947 .. 39.2072 | 3.5000 .. 11.5000 |
| `T` | 8 | 26.7632 | 1.6382 | 39.6250 .. 45.4276 | 3.5000 .. 11.5000 |
| `I` | 4 | 20.2105 | 2.5263 | 46.2105 .. 48.7368 | 3.5000 .. 11.5000 |
| `K` | 15 | 40.2978 | 1.3552 | 49.7895 .. 55.8947 | 3.5000 .. 11.5000 |
| `2` | 14 | 37.8595 | 1.1579 | 60.9474 .. 67.0526 | 3.5000 .. 11.5000 |
| `dot` | 4 | 5.1191 | 2.2105 | 68.1053 .. 70.4211 | 3.5000 .. 5.7105 |
| `0_bottom` | 8 | 21.0526 | 1.0526 | 71.5789 .. 77.6842 | 3.5000 .. 7.2500 |
| `0_top` | 8 | 21.0526 | 1.0526 | 71.5789 .. 77.6842 | 7.7500 .. 11.5000 |

- Total pocket floor area: `270.1580 mm²` (`1470.0000 - 1199.8420 mm²`)
- Total text bbox: `X = 20.1053 .. 77.6842 mm` (`57.5789 mm` wide), `Y = 3.5000 .. 11.5000 mm` (`8.0000 mm` tall, centred at `Y = 7.5000 mm`)

## Coordinate system for the rebuild

Flat local frame on XY:

- Origin: lower-left corner of the `98.000 × 15.000 mm` back face (`X = 0, Y = 0, Z = 0`)
- `+X`: along the `98.000 mm` plate width (left to right reading `JOLTIK 2.0`)
- `+Y`: along the `15.000 mm` plate height (bottom to top reading `JOLTIK 2.0`)
- `+Z`: through thickness (`z = 0..thickness`), back face at `Z = 0`, front face at `Z = thickness`
- Mounting plane: XY, back face on `Z = 0`

## Process and material

- Process: 3D print (`CAD/STL/Joltik_logo.STL` is a mesh of this part; no cut file exists in `CAD/CUT/`).
- Material: PETG (see `journal/decisions/2026-12-20-part-materials.md`).
- Density is not stated, so mass is not claimed. (SolidCraft's `Default` density of `1.29 g/cm³` on the imported body is not treated as a material.)

## Critical mates

- Back face (`Z = 0`) mounts flush against the front face of `Front plate` (`Boss-Extrude1`).
- Width `98.000 mm` matches `Front plate` width.
- No fastener holes are present in this solid (attached by adhesive or dual-color/print bond in practice; attachment method is not encoded in geometry).
- Minimum horizontal gap between `0_bottom` / `0_top` and `O_bottom` / `O_top` is `0.500 mm`; minimum pocket edge length is `1.053 mm`.
- Plate thickness (`1.000 mm`) and pocket depth (`0.500 mm`) leave a `0.500 mm` solid backing wall behind the letters.

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X | `98.000 mm` | `0.02 mm` |
| Bounding box Y | `15.000 mm` | `0.02 mm` |
| Bounding box Z | `1.000 mm` | `0.02 mm` |
| Closed body | yes (1 shell) | — |
| Logical / planar faces | `113` | exact |
| Volume vs source | `1334.921 mm³` | `0.5 mm³` |
| Center of mass (local) | `(49.090, 7.508, 0.475)` mm | `0.02 mm` |
| Pocket floor area / count | 11 pockets, floor at `Z = 0.500 mm` | `0.05 mm²` |
| Sketch degrees of freedom | `0` on all sketches | exact |
| Parameter rebuild (`thickness = 1.5 mm`) | bbox Z `1.500 mm`, volume `2069.921 mm³` | `0.5 mm³` |
| Visual orientation (`top`, `iso`) | `JOLTIK 2.0` reads upright left-to-right, not mirrored | visual |

Volume is a comparison against the imported source solid, not a design driver.

## Rebuild

- Design: `CAD/cad/solidcraft/joltik_logo/joltik_logo.sc`
- Command script: `CAD/cad/solidcraft/joltik_logo/joltik_logo.json`
- Generator: `CAD/cad/solidcraft/joltik_logo/build_joltik_logo.py`
- Body: `joltik_logo` (single closed shell on XY, `z = 0..thickness`)
- Named parameters: `plate_width = 98 mm`, `plate_height = 15 mm`, `thickness = 1 mm`, `pocket_depth = 0.5 mm`, `text_scale = 1`
- Feature tree:
  1. `plate_outline` (sketch on `XY`, 4 curves, 1 profile, `dof 0`)
  2. `plate_base` (`solid.extrude`, `+Z`, `thickness`, new body `joltik_logo`)
  3. `front_face` (`construct.plane.offset`, `XY + thickness`)
  4. `letter_pockets` (sketch on `front_face`, 96 curves across 11 closed loops, 11 profiles, `dof 0`, parameterized via `plate_width / 2 ± text_scale * dx` and `plate_height / 2 ± text_scale * dy`)
  5. `pocket_cut` (`solid.extrude`, `-Z`, `pocket_depth`, cut into `joltik_logo`)

## Check results

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X | `98.000 mm` | `98.000000 mm` (`0.0..98.0`) | pass |
| Bounding box Y | `15.000 mm` | `15.000000 mm` (`0.0..15.0`) | pass |
| Bounding box Z | `1.000 mm` | `1.000000 mm` (`0.0..1.0`) | pass |
| Closed body | yes (1 shell) | yes (1 shell) | pass |
| Logical / planar faces | `113` | `113` planar (`300` edges, `200` vertices) | pass |
| Volume vs source | `1334.921012 mm³` | `1334.921012 mm³` (Δ `−3.4e−10 mm³`) | pass |
| Surface area vs source | `3311.237839 mm²` | `3311.237839 mm²` (Δ `−2.1e−10 mm²`) | pass |
| Center of mass (local) | `(49.090247, 7.507735, 0.474703)` mm | `(49.090247, 7.507735, 0.474703)` mm (norm Δ `1.70e−12 mm`) | pass |
| Pocket floors | 11 pockets at `Z = 0.500 mm`, `270.158 mm²` | 11 pockets at `Z = 0.500 mm`, `270.157976 mm²` | pass |
| Top / bottom faces | `1199.842 mm²` / `1470.000 mm²` | `1199.842024 mm²` / `1470.000000 mm²` | pass |
| Sketch degrees of freedom | `0` on both sketches | `plate_outline`: `0`, `letter_pockets`: `0` | pass |
| Timeline errors / warnings | none | none (all 5 features clean) | pass |
| Rebuild: `thickness = 1.5 mm` | bbox Z `1.500 mm`, vol `2069.921 mm³`, `113` faces, `dof 0` | bbox Z `1.500 mm`, vol `2069.921012 mm³`, `113` faces, `dof 0` | pass |
| Rebuild: `text_scale = 0.9` | vol `1360.586 mm³`, `113` faces, `dof 0` | vol `1360.586020 mm³`, `113` faces, `dof 0` | pass |
| Visual orientation (`top`, `iso`) | `JOLTIK 2.0` upright, left-to-right, recessed top face | verified in both PNGs, not mirrored | pass |

## Views

- Isometric: `CAD/reports/2026-12-20-joltik-logo-iso.png`
- Top (looking down `-Z`): `CAD/reports/2026-12-20-joltik-logo-top.png`

## Open risks and notes

- **Mass not claimed**: PETG density is not stated in `journal/decisions/2026-12-20-part-materials.md` (SolidCraft's `Default` `1.29 g/cm³` is ignored).
- **Thin FDM walls**: `0.500 mm` backing floor behind the letters and `0.500 mm` horizontal bridges splitting `O` and `0` are thin for standard 0.4 mm FDM nozzles / 0.2 mm layers (2–3 layers for the floor, ~1 perimeter for the bridges). Verify slicing preview before printing.
- **No mounting features**: No holes, tabs, or pins exist in the source solid; bonding/attachment to `Front plate` is not captured in geometry.
- **Flat local build**: Rebuilt flat on XY (`z = 0..thickness`). In `CAD/Joltik2.0 Assembly.sc`, place rotated 60° about X (30° from vertical, outward normal `[0, -0.866025, 0.5]`) flush on the top edge of `Front plate` (`Boss-Extrude1`).
- **Source lettering coordinate note**: The source `X` vertices sit on a `1/19 mm` grid (e.g., `20.105263 mm`) centred at `X = 48.894737 mm` (`−0.105263 mm` from plate centre `49.0 mm`); exact measured coordinates were preserved verbatim to match the source solid.
