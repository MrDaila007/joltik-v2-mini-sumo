# Joltik V2 logo backing wedge redraw

Date: 2026-12-20

## Design before modeling

- Reference: `Boss-Extrude1 (3)` (`Part2^Joltik2.0 Assembly`) in [the imported SolidCraft assembly](../Joltik2.0%20Assembly.sc).
- Process and material: unspecified (likely FDM PETG spacer/backing wedge seated behind `Joltik_logo` / above the front edge of `Main_1`, not confirmed). No grade or density is stated, so mass is unspecified.
- Coordinates: local origin is the source bounding-box minimum at `(626.1123884806249, -1298.6068556244843, 884.9513484484112)` mm in assembly coordinates. `+X` runs along the 88 mm length, `+Y` points toward the vertical rear face, `+Z` points up. Bottom face lies on XY (`z = 0`).
- Source targets: one closed solid, `88.000000 × 3.882286 × 6.724317` mm (60° front slope: `height = depth × tan(60°)`), `1125.112492 mm³`, `1632.968341 mm²`, `9` logical faces (`7` plane, `2` cylinder; `10` kernel faces).
- Critical mates: two R1.5 vertical cylindrical notches centered on the left/right ends (`X = 0` and `X = 88 mm`, `Y = 1.922650 mm`), clearing the vertical mounting hardware at the sides of the logo/front plate.
- Acceptance: closed solid, exact bounding box, volume, surface area, COM, 9 logical faces (`7 plane, 2 cylinder`), sketch `dof = 0`, parameter rebuild checks, and visual snapshots.

## Build

- Files: `CAD/cad/solidcraft/logo_backing/logo_backing.json` → `logo_backing.sc`.
- Parameters: `length` (88 mm), `depth` (3.8822861413913 mm), `slope_deg` (60 deg), `notch_d` (3 mm), `notch_y` (1.9226497308123 mm).
- Sketch `wedge_profile` uses explicit YZ plane (`x_dir = [0, 1, 0]`, `y_dir = [0, 0, 1]`) with `fix` on `l1.start`, horizontal/vertical/coincident constraints, `length = depth`, and `angle = slope_deg`.

## Verification

| Check | Source `Boss-Extrude1 (3)` | Rebuilt `logo_backing` | Delta / Result |
| --- | --- | --- | --- |
| Body closed | `True` | `True` | Match |
| Bounding box (mm) | `88.000000 × 3.882286 × 6.724317` | `88.000000 × 3.882286 × 6.724317` | Match |
| Volume (mm³) | `1125.112492` | `1125.112492` | `+5.0e-10 mm³` |
| Surface area (mm²) | `1632.968341` | `1632.968341` | `+4.3e-10 mm²` |
| Local COM (mm) | `[44.000000, 2.595994, 2.248197]` | `[44.000000, 2.595994, 2.248197]` | Match |
| Logical faces | `9` (`7 plane, 2 cylinder`) | `9` (`7 plane, 2 cylinder`) | Exact match |
| Sketch / timeline | — | `wedge_profile` `dof = 0`, `0` errors/warnings | Pass |
| Reference assembly | `3097882` bytes (`2026-12-20 03:24:41`) | Unchanged | Pass |

### Parameter rebuild checks

| Parameter override | Closed | Volume (mm³) | Size (mm) | Faces | Timeline / DOF errors |
| --- | --- | --- | --- | --- | --- |
| `length = 90 mm` | `True` | `1151.2182` | `90.000000 × 3.882286 × 6.724317` | `9` | `0 / 0` |
| `notch_d = 3.5 mm` | `True` | `1116.6122` | `88.000000 × 3.882286 × 6.724317` | `9` | `0 / 0` |
| `slope_deg = 55 deg` | `True` | `927.7021` | `88.000000 × 3.882286 × 5.544479` | `9` | `0 / 0` |

## Views

- Isometric: `reports/2026-12-20-logo-backing-iso.png`
- Top: `reports/2026-12-20-logo-backing-top.png`

## Open risks and limits

- Material and manufacturing process are not yet confirmed (not listed in `journal/decisions/2026-12-20-part-materials.md`), so mass is unspecified.
- Small triangular end lips where the R1.5 notches intersect the 60° front ramp (`0.155 mm²` end facets) are thin slivers and may round off if FDM printed.
- `compare_step.py` exact STEP XOR check was not run (`uv` / `build123d` not installed).
