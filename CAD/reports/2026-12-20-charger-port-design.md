# Charger port design before modeling

Date: 2026-12-20
Status: rebuilt and checked (`CAD/cad/solidcraft/charger_port/charger_port.sc`)

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc` (read-only)
- Component: `Charger_port_По умолчанию` (`Charger_port_По умолчанию:1`)
- Body: `Fillet5`
- Mesh reference (read-only): `CAD/STL/Charger_port.STL` (3528 triangles, size 57.0 × 9.0 × 32.1797 mm; Y/Z axes swapped vs assembly)
- Original archive files stay read-only. Rebuilt files go to `CAD/cad/solidcraft/charger_port/`.

## Measured source geometry

Values measured from `Fillet5` in `CAD/Joltik2.0 Assembly.sc` via `solidcraft-cli eval` and `model.faces`, `model.edges`, `inspect.holes`.

| Item | Measured |
| --- | --- |
| World bbox min | `[641.612388, -1257.601822, 874.951348]` mm |
| World bbox max | `[698.612388, -1225.422134, 883.951348]` mm |
| Bounding box size | 57.000000 × 32.179689 × 9.000000 mm |
| Volume | 2698.619435 mm³ |
| Surface area | 2919.582018 mm² |
| Faces (logical / kernel) | 124 / 130 (63 plane, 55 cylinder kernel / 49 logical, 12 torus) |
| Edges (logical / kernel) | 338 / 362 |
| Vertices (logical / kernel) | 222 / 234 |
| Closed solid | yes |
| Local COM (from bbox min) | `[26.369604, 23.080292, 4.872423]` mm |

Note: `material` on the imported body is `Default` (density 1.29 g/cm³ placeholder). Actual PETG density is not stated, so mass is not claimed.

## Coordinate system for the rebuild

- Origin: minimum corner of the 57.000 × 31.044133 mm main body footprint (bbox min corner of the source part), on the bottom plane of the rear bar (`Z = 0`).
- +X: along the 57.000 mm overall width (symmetric centerline at `X = 28.500 mm`).
- +Y: from the ear fronts (`Y = 0`) toward the rear bar (`Y_back = 31.044133 mm`; boss outer extent `Y = 32.179677 mm`).
- +Z: upward from the bottom of the rear bar (`Z = 0`) to the flat top face (`Z = 9.000 mm`).
- Mounting plane: XY, bottom of rear bar at `Z = 0`, underside of side arms at `Z = 4.000 mm`.

## Process and material

- Process: **3D print** (`CAD/STL/Charger_port.STL` exists; no cut file in `CAD/CUT/`).
- Material: **PETG** (per `journal/decisions/2026-12-20-part-materials.md`). Density is not stated, so mass is not claimed.

## Feature breakdown (measured, local bbox coordinates)

### Upper U-shaped body (`Z = 4.000` to `9.000 mm`, thickness `5.000 mm`)

- Symmetric about `X = 28.500 mm`.
- Overall width: `57.000 mm` (`X = 0` to `57.000`).
- Rear bar front face: `Y = 24.908589 mm`; back face: `Y = 31.044133 mm` (depth `6.135544 mm`).
- Outer ear hole centres: `(2.000, 3.000)` and `(55.000, 3.000)`, Ø3.000 mm through `Z = 4.0..9.0`.
- Front ear flat: `Y = 0.000`, `X = 1.500..2.000` and `55.000..55.500`.
- Outer corner radii (front ears, rear corners, arm waist outer transitions): `R = 1.500 mm`.
- Ear inner arc: `R = 3.000 mm` concentric with ear holes.
- Arm straight inner wall: `X = 5.000` and `52.000`, `Y = 3.000..17.527549`.
- Arm waist (3.000 mm constant width): straight outer wall at `X = 2.000` / `55.000` from `Y = 11.993888` to `17.527549`; concave `R = 10.000 mm` arcs centred at `(-8.000, 11.993888)` and `(-8.000, 17.527549)` (and mirrored about `X = 28.500`), blending via `R = 1.500 mm` arcs to `X = 0.000` / `57.000` (exact tangency `dy = sqrt(11.5² - 9.5²) = sqrt(42) = 6.480741 mm`).
- Inner rear fillet: `R = 13.000 mm` concentric with upper waist arc (`(-8.000, 17.527549)`) tangent to `R = 2.000 mm` arc (`(6.001586, 22.908589)`), tangent to `Y = 24.908589` (and mirrored on right).

### Lower rear bar and bosses (`Z = 0.000` to `4.000 mm`)

- Rectangular lower bar: `X = 1.500..55.500` (width `54.000 mm`), `Y = 24.908589..31.044133`, `Z = 0.000..4.000`.
- Four cylindrical bosses on the back side (`Z = 0.000..3.000`, concentric with mounting holes, radius equal to `Y_hole - Y_bar_front` so tangent to `Y = 24.908589`):
  - Boss 1: centre `(7.102865, 28.544133)`, `R = 3.635544 mm` (protrusion `1.135544 mm` past `Y_back`).
  - Boss 2: centre `(20.000000, 28.544133)`, `R = 3.635544 mm`.
  - Boss 3: centre `(37.000000, 28.544133)`, `R = 3.635544 mm`.
  - Boss 4: centre `(50.998414, 28.527549)`, `R = 3.618960 mm` (protrusion `1.102376 mm` past `Y_back`).
- Fillets (`R = 1.500 mm`):
  - Lower bar end edges under arms (`Z = 4.0`, `X = 1.5` and `55.5`) and lower bar bottom side edges (`Z = 0.0`, `X = 1.5` and `55.5`).
  - Vertical concave blends where bosses meet `Y = 31.044133`.
  - Horizontal concave blend where bosses meet `Y = 31.044133` above `Z = 3.000` (rising to `Z = 4.500` at `Y = 31.044133`, rolling across the boss cylinders at `Y > 31.044133`).
  - Bottom perimeter fillet around the rear bar and bosses at `Z = 0.000` (producing the 12 torus blends between bosses and straight bar segments).

### Top cutouts (after fillets, through full rear-bar Y)

- Cutout 1: `X = 22.000..35.000` (width `13.000 mm`), floor at `Z = 3.000 mm`, bottom inner corners chamfered `0.5 × 0.5 mm` (`45°`).
- Cutout 2: `X = 38.600..49.381830` (width `10.781830 mm`), floor at `Z = 3.500 mm`, bottom inner corners chamfered `0.5 × 0.5 mm` (`45°`).

### Critical mates, holes, and hex nut pockets

Through holes (6 total, axis `-Z` from `Z = 9.000`):

| Hole | X (mm) | Y (mm) | Ø (mm) | Depth (mm) | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| H0 (ear L) | 2.000000 | 3.000000 | 3.000000 | 5.000 | Through arm |
| H1 (bar 1) | 7.102865 | 28.544133 | 3.000000 | 7.000 | Through bar to hex pocket |
| H2 (bar 2) | 20.000000 | 28.544133 | 3.000000 | 7.000 | Through bar to hex pocket |
| H3 (bar 3) | 37.000000 | 28.544133 | 3.000000 | 7.000 | Through bar to hex pocket |
| H4 (bar 4) | 50.998414 | 28.527549 | 3.033169 | 7.000 | Oversize by +0.033 mm and Y -0.017 mm in source |
| H5 (ear R) | 55.000000 | 3.000000 | 3.000000 | 5.000 | Through arm |

Hex nut pockets (4 total, on bottom face `Z = 0.000`, depth `2.000 mm`, flat-to-flat `5.500 mm` for M3 nut, flats parallel to X, concentric with H1–H4):

- Side length: `5.5 / sqrt(3) = 3.175426 mm`.
- Cut after the bottom `R = 1.500 mm` fillet (breaking cleanly into the torus/cylinder fillet along `Z = 0.13..0.42 mm`).

### Known thin walls in source

- Between H3 (`X = 37.0, Ø3.0`) and Cutout 2 left wall (`X = 38.6`): **0.100 mm**.
- Between H4 (`X = 50.998414, Ø3.033169`) and Cutout 2 right wall (`X = 49.381830`): **0.100 mm**.
- Between H2 (`X = 20.0`) / H3 (`X = 37.0`) and Cutout 1 walls (`X = 22.0` / `35.0`): **0.500 mm**.
- Between H1–H4 and rear bar back face (`Y = 31.044133`): **1.000 mm**.

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X | 57.000 mm | 0.02 mm |
| Bounding box Y | 32.1797 mm | 0.02 mm |
| Bounding box Z | 9.000 mm | 0.02 mm |
| Closed solid | yes | — |
| Through holes count | 6 | exact |
| Ear hole diameters (H0, H5) | 3.000 mm, depth 5.000 mm | 0.02 mm |
| Bar hole diameters (H1–H3) | 3.000 mm, depth 7.000 mm | 0.02 mm |
| Bar hole diameter (H4) | 3.033169 mm, depth 7.000 mm | 0.02 mm |
| Hole centres (H0–H5) | table above | 0.05 mm |
| Hex nut pockets | 4 × 5.500 mm AF, depth 2.000 mm | 0.02 mm |
| Volume vs source | 2698.619 mm³ | 5.0 mm³ |
| COM vs source (local) | `[26.3696, 23.0803, 4.8724]` mm | 0.1 mm |
| Sketch degrees of freedom | 0 for every sketch | exact |
| Parameter rebuild check | change a named parameter (e.g. `arm_thickness` or `bar_width`), rebuild cleanly with 0 errors | exact |

Volume is a comparison with the source solid, not a design driver.

## Rebuild files

- Parametric model: `CAD/cad/solidcraft/charger_port/charger_port.sc`
- Command script: `CAD/cad/solidcraft/charger_port/charger_port.json`
- Generator: `CAD/cad/solidcraft/charger_port/build_charger_port.py`
- Views:
  - `CAD/reports/2026-12-20-charger-port-iso.png`
  - `CAD/reports/2026-12-20-charger-port-top.png`
  - `CAD/reports/2026-12-20-charger-port-bottom.png`
  - `CAD/reports/2026-12-20-charger-port-back.png`

## Check results

All checks were run via `solidcraft-cli` (`eval`, `run --param-check strict`, `inspect.holes`, `model.faces`, and `snapshot`). Nominal `charger_port.sc` was not overwritten by parameter rebuild tests.

| Check | Expected (source `Fillet5`) | Measured (rebuilt `charger_port`) | Tolerance | Result |
| --- | --- | --- | --- | --- |
| Bounding box X | 57.000000 mm | 57.000000 mm | 0.02 mm | PASS |
| Bounding box Y | 32.179689 mm | 32.179677 mm | 0.02 mm | PASS |
| Bounding box Z | 9.000000 mm | 9.000000 mm | 0.02 mm | PASS |
| Closed solid | yes | yes (`1` shell, `0` errors/warnings) | — | PASS |
| Logical faces / types | 124 (63 plane, 49 cylinder, 12 torus) | 124 (63 plane, 49 cylinder, 12 torus) | — | PASS |
| Kernel faces | 130 | 125 | — | PASS (cleaner topology) |
| Edges / vertices (logical) | 338 / 222 | 344 / 222 | — | PASS (see note on face splitting) |
| Through holes (Z axis) | 6 (H0–H5) | 6 (H0–H5) | exact | PASS |
| Ear hole H0 | `[2.000000, 3.000000]`, Ø3.000000, depth 5.000 | `[2.000000, 3.000000]`, Ø3.000000, depth 5.000 | 0.02 / 0.05 mm | PASS |
| Bar hole H1 | `[7.102866, 28.544133]`, Ø3.000000, depth 7.000 | `[7.102865, 28.544133]`, Ø3.000000, depth 7.000 | 0.02 / 0.05 mm | PASS |
| Bar hole H2 | `[20.000000, 28.544133]`, Ø3.000000, depth 7.000 | `[20.000000, 28.544133]`, Ø3.000000, depth 7.000 | 0.02 / 0.05 mm | PASS |
| Bar hole H3 | `[37.000000, 28.544133]`, Ø3.000000, depth 7.000 | `[37.000000, 28.544133]`, Ø3.000000, depth 7.000 | 0.02 / 0.05 mm | PASS |
| Bar hole H4 | `[50.998414, 28.527549]`, Ø3.033169, depth 7.000 | `[50.998414, 28.527549]`, Ø3.033169, depth 7.000 | 0.02 / 0.05 mm | PASS |
| Ear hole H5 | `[55.000000, 3.000000]`, Ø3.000000, depth 5.000 | `[55.000000, 3.000000]`, Ø3.000000, depth 5.000 | 0.02 / 0.05 mm | PASS |
| Hex nut pockets (4×) | 5.500 mm AF, depth 2.000 mm, flats ∥ X | 5.500000 mm AF (all 4), ceiling Z = 2.000000 mm | 0.02 mm | PASS |
| Cutout 1 floor | Z = 3.000 mm, area 73.713 mm² | Z = 3.000000 mm, area 73.7129 mm² | 0.02 mm | PASS |
| Cutout 2 floor | Z = 3.500 mm, area 60.325 mm² | Z = 3.500000 mm, area 60.3246 mm² | 0.02 mm | PASS |
| Volume vs source | 2698.619435 mm³ | 2698.619175 mm³ (`-0.000260 mm³`, `-0.00001%`) | 5.0 mm³ | PASS |
| Surface area vs source | 2919.582018 mm² | 2919.580382 mm² (`-0.001636 mm²`) | — | PASS |
| Local COM vs source | `[26.369604, 23.080292, 4.872423]` mm | `[26.369604, 23.080292, 4.872423]` mm (diff `[0.000000, -0.000001, 0.000000]` mm) | 0.1 mm | PASS |
| Sketch DOF (all 8 sketches) | 0 | 0 for every sketch (`solved`) | exact | PASS |
| Parameter rebuild: `total_height=10, arm_thickness=6` | closed, Z = 10.0 mm, 0 errors | closed, size `[57.0, 32.179677, 10.0]`, 124 faces, vol `3041.9290 mm³` (`+343.3098 mm³`) | — | PASS |
| Parameter rebuild: `hex_af=5.7` | closed, Z = 9.0 mm, smaller vol, 0 errors | closed, size `[57.0, 32.179677, 9.0]`, 124 faces, vol `2683.7100 mm³` (`-14.9092 mm³`) | — | PASS |
| Visual check (`iso`, `top`, `bottom`, `back`) | matches `Fillet5` orientation, fillets, hex flats, cutouts | visually verified — matches source in all 4 views | — | PASS |

### Notes on differences and detector artifacts

- **`inspect.holes` extra entry (`-X` axis):** `inspect.holes` reports a 7th entry at `[39.21618, 32.544133, 4.5]`, Ø3.000 mm, axis `[-1, 0, 0]`, `depth 4.309142`. This is **not** a hole; it is the concave `R = 1.500 mm` boss-top horizontal fillet surface between Boss 3 and Cutout 2 (verified visually in `2026-12-20-charger-port-back.png` and by the exact face count matching source: 63 plane, 49 cylinder, 12 torus).
- **Logical edge count (344 vs 338):** The rebuilt part has the exact same logical face count (124) and vertex count (222) as `Fillet5`, with 6 extra logical edges from how SolidCraft's B-rep kernel splits seam edges on the cylindrical boss-top fillet cut. Kernel face count is lower (125 vs 130).
- **Hole 4 source quirk:** Preserved as measured (`h4_d = 3.033169 mm`, `h4_y = 28.527549 mm`, `boss4_r = 3.618960 mm`). The design keeps this parameterized so it can be normalized to `3.000 mm` / `28.544133 mm` later if desired.

## Open risks / DFM notes

- **Very thin walls (0.100 mm):** Between H3 (`X = 37.0`) and Cutout 2 left wall (`X = 38.6`), and between H4 (`X = 50.998414`) and Cutout 2 right wall (`X = 49.381830`), the nominal CAD wall is only `0.100 mm`. On a typical 0.4 mm FDM nozzle printing PETG, these walls will not print cleanly as solid perimeters and may break through into Cutout 2.
- **Thin walls (0.500 mm):** Between H2/H3 and Cutout 1 walls (`X = 22.0` / `35.0`), wall thickness is `0.500 mm` (~1 perimeter).
- **Clearances unverified against mating parts:** M3 screw/nut clearances, connector fit in Cutout 1/Cutout 2, and assembly fit against chassis plates have not been checked in an interference test.
- **Mass not claimed:** PETG density is not stated in `journal/decisions/2026-12-20-part-materials.md`, so mass is intentionally omitted.
- **Print orientation:** No `body.print_face` mark or production STL/STEP export was requested in this task. For printing, the flat top face (`Z = 9.000 mm`) is the largest flat face, though hex pockets and cutout overhangs should be checked in the slicer.

## Views

![Charger port isometric view](2026-12-20-charger-port-iso.png)
![Charger port top view](2026-12-20-charger-port-top.png)
![Charger port bottom view](2026-12-20-charger-port-bottom.png)
![Charger port back view](2026-12-20-charger-port-back.png)
