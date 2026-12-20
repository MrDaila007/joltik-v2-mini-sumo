# Joltik V2 native SolidCraft assembly

Date: 2026-12-20

## Design before modeling

- Reference: 18 custom bodies inside [the imported SolidCraft assembly](../Joltik2.0%20Assembly.sc) (`137` total bodies; remaining `119` are purchased parts and are not included in this assembly).
- Output: `CAD/cad/solidcraft/assembly/joltik_v2_assembly.sc` built from `CAD/cad/solidcraft/assembly/build_assembly.py` → `joltik_v2_assembly.json`.
- Origin and axes: shifted so that `base_plate` bounding-box minimum sits at `(0, 0, 0)` mm (source assembly origin `(621.1123884806129, −1313.9024916483008, 856.9585297210882)` mm). `+X` across the robot width, `+Y` from front ramp toward rear, `+Z` up.
- Grounding: `base_plate` (`occ=2`) is inserted first and grounded automatically (`fixed: [0, 2]`). No kinematic joints are added yet.
- Linking: 13 linked `.sc` components (`../<part>/<part>.sc`), with `reuse: true` for the 5 paired parts (`side_panel`, `weight_boost`, `motor_bracket`, `wheel_disc`, `tire`) yielding 18 occurrences.
- Materials/mass: material grades and densities are unspecified; mass is not claimed.

## Placement verification vs `Joltik2.0 Assembly.sc` (shifted by `−ORG`)

Ambiguous orientations were disambiguated against the source bodies via `inspect.compare` (`spacing = 1.5 mm`, `measure_regions = false`) and COM-derived X-axis rotation for `wheel_disc_R` (`−14.8614°` around world X axis reduced max deviation from `1.9892 mm` to `0.0120 mm`).

| Occurrence | Component | Source body | `ΔV` (mm³) | `ΔCOM` (mm) | `ΔBBox min` (mm) | `ΔBBox max` (mm) | Orientation notes |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| `base_plate` | `base_plate` | `Бобышка-Вытянуть1` | `+0.0000` | `0.00000` | `0.00000` | `0.00000` | `I` (grounded) |
| `main_chassis` | `main_chassis` | `Cut-Extrude10` | `−23.6393` | `0.01154` | `0.00000` | `0.00000` | `I`, bbox-min aligned |
| `top_plate` | `top_plate` | `Вырез-Вытянуть3` | `+0.0000` | `0.00000` | `0.00000` | `0.00000` | `I` |
| `front_plate` | `front_plate` | `Boss-Extrude1` | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | `I` |
| `side_panel` | `side_panel` | `Cut-Extrude1` (`:2`) | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | rotated `(Z→X, X→Y, Y→Z)` |
| `side_panel_R` | `side_panel` | `Cut-Extrude1` | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | rotated `(Z→X, X→Y, Y→Z)` |
| `weight_boost` | `weight_boost` | `Fillet2` (`:2`) | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | `diag(−1, 1, −1)` |
| `weight_boost_R` | `weight_boost` | `Fillet2` | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | `I` |
| `motor_bracket` | `motor_bracket` | `Скругление3` (`:2`) | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | `I` |
| `motor_bracket_R` | `motor_bracket` | `Скругление3` | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | `I` |
| `wheel_disc` | `wheel_disc` | `NONE` (`Sumo_weel:2`) | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | axle `Y=72.0446, Z=9.0` |
| `wheel_disc_R` | `wheel_disc` | `NONE` | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | axle `Y=72.0446, Z=9.0`, `Rx(−14.8614°)` |
| `tire` | `tire` | `Бобышка-Вытянуть1 (2)` (`:2`) | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | axle `Y=72.0446, Z=9.0` |
| `tire_R` | `tire` | `Бобышка-Вытянуть1 (2)` | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | axle `Y=72.0446, Z=9.0` |
| `joltik_logo` | `joltik_logo` | `Boss-Extrude3 (2)` | `−0.0000` | `0.00000` | `0.00000` | `0.00000` | `Rx(+60°)` |
| `logo_backing` | `logo_backing` | `Boss-Extrude1 (3)` | `+0.0000` | `0.00000` | `0.00000` | `0.00000` | `I` |
| `servo_mount` | `servo_mount` | `Cut-Extrude2` | `+0.0774` | `0.00017` | `0.00000` | `0.00000` | `I` |
| `charger_port` | `charger_port` | `Fillet5` | `−0.0003` | `0.00000` | `0.00000` | `0.00001` | `I` |

## Overall geometry and link checks

- Bodies: `18` solid bodies, `0` open bodies.
- Overall bounding box: `min = [0.0000, −3.5000, −4.5000] mm`, `max = [98.0000, 88.4803, 45.9928] mm`, envelope `98.0000 × 91.9803 × 50.4928 mm`.
- Total volume / area: `103,096.2012 mm³` / `90,978.6323 mm²`.
- Linked files (`component.links`): `13/13` `found = True`, `changed = False`.
- Grounding (`joint.list`): `fixed = [0, 2]`, `joints = 0`, `errors = []`, `conflicts = []`.
- Reference assembly: `CAD/Joltik2.0 Assembly.sc` unchanged (`3097882` bytes, `2026-12-20 03:24:41.739684508 +0300`).

## Interference check (`inspect.interference`)

Compared directly against the same 18 custom bodies in `Joltik2.0 Assembly.sc` (`39` candidate pairs, `15` mesh-cleared, `24` intersected):

| Pair | Native overlap (mm³) | Source overlap (mm³) | Interpretation |
| --- | ---: | ---: | --- |
| `base_plate` ↔ `front_plate` | `63.6529` | `63.6529` | Matches source welded/corner overlap exactly |
| `base_plate` ↔ `side_panel` (L & R) | `0.4052` each | `0.4052` each | Matches source sheet-metal corner overlap exactly |
| `top_plate` ↔ `front_plate` | `26.1436` | `26.1436` | Matches source corner overlap exactly |
| `wheel_disc` ↔ `tire` (L & R) | `580.4072` each | `580.4072` each | Intended radial stretch fit (0.5 mm radial interference) |
| `main_chassis` ↔ `front_plate` | `unchecked` | `unchecked` | SMLib coplanar Boolean error in both native and source |

No new interferences were introduced by the SolidCraft redraw.

## Views

- Isometric: `reports/2026-12-20-assembly-iso.png`
- Front: `reports/2026-12-20-assembly-front.png`
- Back: `reports/2026-12-20-assembly-back.png`
- Top: `reports/2026-12-20-assembly-top.png`
- Bottom: `reports/2026-12-20-assembly-bottom.png`
- Right: `reports/2026-12-20-assembly-right.png`

Visual check confirms: `JOLTIK 2.0` logo reads right-side-up on the 60° front ramp backed by `logo_backing`; front sensor cutouts align through `front_plate` and `main_chassis`; `side_panel` cutouts align with chassis rail holes; `motor_bracket`s sit symmetrically inside `wheel_disc`/`tire` pairs; `servo_mount` sits flush atop `top_plate` and `charger_port` sits flush underneath.

## Open risks and limits

- **119 purchased parts excluded**: motors, servo, PCB, fasteners, sensors, battery, switch, etc. are not inserted yet, so collisions with bought hardware were not checked.
- **No kinematic joints or rigid group**: only `base_plate` is grounded (`dof = 0`); the remaining 17 occurrences are free (`dof = 6`).
- **One unchecked pair**: `main_chassis` ↔ `front_plate` fails SMLib Boolean in both the native and source assemblies (`split_intersecting_proto_edges` / `proto edge is deleted`).
- **Sheet-metal corner overlaps inherited from source**: `base_plate` ↔ `front_plate` (`63.65 mm³`), `top_plate` ↔ `front_plate` (`26.14 mm³`), and `base_plate` ↔ `side_panel` (`0.41 mm³` each) match the original SolidWorks model and are not flagged as intended contacts yet; review before laser-cutting/welding.
- **Material grades/densities unspecified**: total mass and center-of-mass budget are not claimed.
- **Component link paths**: SolidCraft resolved relative paths to absolute paths inside `joltik_v2_assembly.sc`; verify relinking if the repository is moved.
