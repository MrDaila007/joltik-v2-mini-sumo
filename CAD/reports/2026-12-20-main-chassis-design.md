# Joltik V2 main chassis redraw

Date: 2026-12-20

## Design before modeling

- Reference: `Cut-Extrude10` (`Main_1`) in [the imported SolidCraft assembly](../Joltik2.0%20Assembly.sc).
- Process and material: FDM in PETG. No grade or density is stated, so mass is unspecified.
- Coordinates: local origin is the source bounding-box minimum at (622.11238848, −1313.03646624, 859.95852972) mm in assembly coordinates. +X spans the chassis, +Y points from the ramp toward the vertical rear, and +Z points up. The bottom mounting plane is XY at z = 0.
- Source targets: one closed solid, 96 × 55.428532 × 23.992819 mm, 29,129.23595 mm³, 261 logical faces. The front mating face is 60° to XY.
- Mounting geometry: nominal 1.878819 mm floor with four Ø2.5 through-holes at XY (13, 50.428532), (20, 23.573188), (76, 23.573188), and (83, 50.428532) mm. Source inspection identified four Ø3 stepped vertical axes, four Ø3 rail holes, two Ø3 inclined holes, and two Ø2 stepped vertical axes. The source hole report contains 22 cylindrical segments.
- Acceptance: check validity, envelope, mounting geometry, material volume and orthographic views against the reference. Record any modeled differences and trial parameter changes.

## Build approach (100% native SolidCraft)

- Script: `CAD/cad/solidcraft/main_chassis/build_main_chassis_native.py` → `main_chassis.json` → `main_chassis.sc`.
- No imported STEP base feature is used; the entire solid (front and rear) is generated from native SolidCraft sketches, extrusions, boxes, cylinders, booleans (`solid.combine`), and fillets.
- Supersedes the earlier hybrid build (`build_main_chassis.py`, retained in the folder for reference).
- Major native features:
  - Main side profile (`chassis_side_profile`) with 60° front ramp, rail step with concave R1 fillet at `STEP_Y = 43.3866`, rear deck, and side blank extruded across `chassis_width` (`96.0 mm`).
  - Interior cavity (`X = 8..88`, `Z = FLOOR` with R0.55 inner channel dipping to `Z = 0.9928` along `Y = 15.5732..55.4285`).
  - Angled side sensor chambers (`u = 9.71394`, 2.0 mm outside the sensor tunnels), center bulkhead recess (`Y = 18.3949`, `Z = FLOOR..16.9928` bounded by 15° walls), and rear upper pocket reliefs (`Z = 14.4788..16.9928`, 15° splayed walls).
  - Four mounting ledges with Ø3 holes, front/rear upper fastener pockets with stepped Ø3 post holes, side windows with upper reliefs, and transverse Ø3 rail holes (`Y = 28.600 / 40.429, Z = 17.493`).
  - Front lower side pockets (`X = 0..10` and `86..96`, `Y = 9.64..14.64`, `Z = 3.5..6.5`) with R0.55 outer fillets on all 4 edges and Ø2 vertical pin holes.
  - Four Ø2.5 floor mounting holes.
  - Bottom shallow recesses (`Z = 0..0.5`), front slots (`X = 1..9`, `Z = 0.5..3.0`, R1.0 corners), L-shaped front pockets (`X = 9..11` bridge + `X = 11..16` leg, `Z = 0..3.0`, R1.0 corners + R0.55 roof fillet), and floor L-slots (`X = 11..16`, `Z = 0..FLOOR`).
  - Two 30° front sensor tunnels (`u = 11.7140..30.2140`, R1.2 corners; left ceiling `14.4788`, right ceiling `14.5788` matching the source's 0.1 mm asymmetry), upper rear pockets (`Z = ceil_z..18.9928`), and front 60° inclined Ø3 holes at `(12, 16.323, 7.887)` / `(84, 16.323, 7.887)`.
  - Outer lens flare tool bodies (`left_lens_tool` / `right_lens_tool`): extruded along the 42.97° outer plane (`0.68165 x - 0.73168 y = 3.71772`) with the R2.0 top corner arc built into the sketch, trimmed to `Y <= 15.5732`, subtracted by the R3.0 convex cylinder (`axis = [0.5, √3/2, 0]`, `og = [11.9967, 2.7105, 1.4703]`), trimmed outside `u <= 9.0342, Z <= 4.4703` and below `FLOOR`, filleted at R3.0 along the outer/cylinder seam (`f88`), and cut via `solid.combine`.
- Named parameters (11): `chassis_width` (96 mm), `chassis_depth` (55.4285320975 mm), `chassis_height` (23.9928187273 mm), `floor_thickness` (1.8788187273 mm), `rear_floor_hole_d` (2.5 mm), `front_floor_hole_d` (2.5 mm), `ledge_hole_d` (3 mm), `post_hole_d` (3 mm), `pin_hole_d` (2 mm), `front_angled_hole_d` (3 mm), `rail_cross_hole_d` (3 mm).

## Verification

| Check | Source `Cut-Extrude10` | Rebuilt `main_chassis` (native) | Delta / Result |
| --- | --- | --- | --- |
| Body closed | `True` | `True` | Match |
| Bounding box (mm) | `96.000000 × 55.428532 × 23.992819` | `96.000000 × 55.428532 × 23.992819` | Match |
| Volume (mm³) | `29129.235948` | `29105.596614` | `−23.639334 mm³` (`−0.0812%`) |
| Surface area (mm²) | `21516.771568` | `21553.253528` | `+36.481960 mm²` (`+0.17%`) |
| Local COM (mm) | `[47.943765, 24.297599, 9.203493]` | `[47.943952, 24.309142, 9.204743]` | `0.0116 mm` |
| Logical faces | `261` (`95 cyl, 147 plane, 19 other`) | `244` (`86 cyl, 150 plane, 8 other`) | Native B-rep (fewer torus/spline splits) |
| Sketches | — | `28` sketches, all `dof = 0` | Pass |
| Timeline errors / warnings | — | `0` errors, `2` non-blocking warnings (`left/right_lens_f88_fillet` tangent_chain note) | Pass |
| `inspect.holes` | `22` segments | `26` segments | All 22 source segments match + 4 Ø3×8 transverse rail holes at `Y = 28.600 / 40.429, Z = 17.493` |
| `inspect.compare` (0.05 mm) | — | Mean `0.0021 mm` (`a→b`, 1.49M pts) / `0.0016 mm` (`b→a`, 1.54M pts); max `1.000 mm` / `0.518 mm` | 6 regions only in native (`4.324 mm³` sampled), 11 only in source (`27.724 mm³` sampled) |
| Reference assembly | `3097882` bytes (`2026-12-20 03:24:41`) | Unchanged | Pass |

### `inspect.compare` largest regions (`tolerance = 0.05 mm`, sampled)

- `only_in_source` `10.346 mm³` (`max 0.149 mm`, `[41.90, 12.35, 10.93]`): source `Cut-Extrude10` inner tunnel wall `f10` has a ~0.73° draft/tilt (`n = [-0.86596, 0.49996, -0.01272]`); native model keeps it vertical/straight.
- `only_in_source` `5.934` + `5.545 mm³` (`max 0.752` / `0.745 mm`, near `[18.64, 10.24, 3.47]` / `[77.49, 10.12, 3.52]`): rear tail of the R3.0 rolling-ball fillet (`f88`) where SolidCraft leaves 1 smooth continuation edge sharp (`tangent_chain: false`).
- `only_in_source` `1.930 mm³` (`max 0.101 mm`, `[76.99, 10.99, 14.14]`): residual around the right ceiling transition.
- `only_in_source` `1.634` + `1.614 mm³` (`max 0.228 mm`): omitted R0.55 roof fillet on the front bottom slot (`X = 1..9, Y = 1.13..9.13, Z = 3.0`, where `Y = 1.13` intersects the 60° ramp).
- `only_in_native` `1.168` + `1.165 mm³` (`max 0.237 mm`, `Y = 15.57`), `0.509` + `0.508 mm³` (`max 1.000 mm`, `[9, 8.13, 0.5]` / `[87, 8.13, 0.5]` slot-to-L-pocket corner), `0.488` + `0.488 mm³` (`max 0.228 mm`).

### Parameter rebuild checks

Parameters were varied independently via `parameters.change` in `solidcraft-cli run` (without overwriting `main_chassis.sc`):

| Parameter override | Closed | Volume (mm³) | ΔV (mm³) | Size (mm) | Errors |
| --- | --- | --- | --- | --- | --- |
| `rear_floor_hole_d = 3.2 mm` | `True` | `29093.821` | `−11.776` | `96 × 55.4285 × 23.9928` | `0` |
| `front_floor_hole_d = 3.0 mm` | `True` | `29097.481` | `−8.116` | `96 × 55.4285 × 23.9928` | `0` |
| `ledge_hole_d = 3.4 mm` | `True` | `29081.469` | `−24.128` | `96 × 55.4285 × 23.9928` | `0` |
| `post_hole_d = 3.4 mm` | `True` | `29009.087` | `−96.510` | `96 × 55.4285 × 23.9928` | `0` |
| `pin_hole_d = 2.4 mm` | `True` | `29091.774` | `−13.823` | `96 × 55.4285 × 23.9928` | `0` |
| `front_angled_hole_d = 3.4 mm` | `True` | `29068.280` | `−37.317` | `96 × 55.4285 × 23.9928` | `0` |
| `rail_cross_hole_d = 3.4 mm` | `True` | `29050.305` | `−55.292` | `96 × 55.4285 × 23.9928` | `0` |
| `chassis_depth = 58.428532 mm` | `True` | `29115.216` | `+9.619` | `96 × 55.4285 × 23.9928` | `0` (rear holes move; outer blank depth stays fixed because `chassis_side_profile` uses `fix` constraints) |

## Views

- Isometric: `reports/2026-12-20-main-chassis-iso.png`
- Front: `reports/2026-12-20-main-chassis-front.png`
- Top: `reports/2026-12-20-main-chassis-top.png`
- Bottom: `reports/2026-12-20-main-chassis-bottom.png`
- Right: `reports/2026-12-20-main-chassis-right.png`

Visual check confirms the 60° front ramp, compound sensor windows with angled lens flare and R2.0/R3.0 blends, front slots, L-shaped bottom pockets, stepped side rails, rail top shelves, front/rear mounting ledges, side windows with upper reliefs, transverse Ø3 holes, and rear floor/post holes match the expected orientation and direction.

## Open risks and limits

- **2 fillet warnings**: `left_lens_f88_fillet` and `right_lens_f88_fillet` use `tangent_chain: false` (because SMLib returned corner edge computation failure on the right side with `tangent_chain: true`), leaving one smooth continuation edge sharp (`~5.5–5.9 mm³` per side vs source spline `f88`/`f97`).
- **Omitted minor blends**: R0.55 roof fillet on the shallow front slot (`~1.6 mm³` per side), and `~0.51 mm³` at the slot-to-L-pocket corner (`max 1.000 mm` deviation at `[9, 8.13, 0.5]` / `[87, 8.13, 0.5]`).
- **Source quirk not copied**: left tunnel inner wall `f10` has a ~0.73° draft/tilt in `Cut-Extrude10` (`10.35 mm³`, `max 0.149 mm`); native keeps the wall straight. The 0.1 mm left/right ceiling height difference (`14.4788` vs `14.5788`) is preserved.
- **Fixed sketch outlines**: all 28 sketches use `sketch.constraint.fix` (`dof = 0`) rather than dimensional/geometric constraints. Consequently, all 7 hole-diameter parameters drive geometry directly, while changing `chassis_width` / `chassis_depth` / `chassis_height` / `floor_thickness` does not resize the fixed blank profile.
- `compare_step.py` exact STEP XOR check was not run (`uv` / `build123d` not installed); SolidCraft's `inspect.compare` was used instead.
- PETG grade/density is unspecified, so mass is not claimed.
- Not yet placed in a new SolidCraft assembly of rebuilt parts; FDM printability/support strategy for the front compound passages and side windows was not evaluated.
