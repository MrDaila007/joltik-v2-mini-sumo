---
date: 2026-12-20
type: plan
area: cad
status: active
tags:
  - plan
  - cad
  - solidcraft
---

# Redraw custom Joltik parts in SolidCraft from STEP

## Objective

Rebuild the custom mechanical parts of Joltik V2 as parametric SolidCraft designs, using the imported STEP assembly as the geometry reference.

## Scope

- Start with the base plate.
- Other custom parts may be rebuilt in parallel as separate designs.
- Purchased parts stay as imported STEP.
- Plates are steel. Other custom parts are PETG prints, except the aluminium wheel disc and the silicone tire. See [[decisions/2026-12-20-part-materials]].
- Original SolidWorks, KOMPAS, DXF, and STL files stay in place.
- `CAD/Joltik2.0 Assembly.sc` stays the imported reference assembly.

## Steps

1. Measure the base plate and record the design notes.
2. Rebuild the base plate and check it against the STEP body and the DXF cut file.
3. Rebuild the other custom parts as separate SolidCraft designs.
4. Compare each rebuilt part with its STEP body before calling it done.

## Status (2026-12-20)

13 of 13 custom parts are rebuilt natively in SolidCraft and checked against `CAD/Joltik2.0 Assembly.sc` (added `Part2^Joltik2.0 Assembly` / `Boss-Extrude1 (3)` logo backing wedge in round 2; replaced the hybrid `Main_1` with a 100% native rebuild in round 2). `CAD/Joltik2.0 Assembly.sc` and the original archive folders (`SolidWorks/`, `STEP/`, `STL/`, `CUT/`) are unchanged.

| Part | Source body | Material | SolidCraft design | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| Base plate | `Бобышка-Вытянуть1` | Steel | `CAD/cad/solidcraft/base_plate/base_plate.sc` | Done | 98 × 87.328 × 3 mm, dof 0; `base_plate.script.json` matches `.sc` export |
| Top plate | `Вырез-Вытянуть3` | Steel | `CAD/cad/solidcraft/top_plate/top_plate.sc` | Done | 96 × 72.610 × 1 mm, 10 × Ø3, dof 0 |
| Front plate | `Boss-Extrude1` | Steel | `CAD/cad/solidcraft/front_plate/front_plate.sc` | Done | 98 × 45.356 × 1 mm (tilted 60°), 31 vs 33 faces, dof 0 |
| Side panel (×2) | `Cut-Extrude1` | Steel | `CAD/cad/solidcraft/side_panel/side_panel.sc` | Done | 56.433 × 24.007 × 1 mm, 2 × Ø3, dof 0 |
| Weight boost (×2) | `Fillet2` | Steel | `CAD/cad/solidcraft/weight_boost/weight_boost.sc` | Done | 13.5 × 35.072 × 10 mm; DXF filename says 2 mm and is mirrored in X |
| Motor bracket (×2) | `Скругление3` | PETG | `CAD/cad/solidcraft/motor_bracket/motor_bracket.sc` | Done | 20 × 30.567 × 15 mm, 96 vs 92 faces, dof 0 |
| Wheel disc (×2) | `NONE` (`Sumo_weel`) | Aluminium | `CAD/cad/solidcraft/wheel_disc/wheel_disc.sc` | Done | Ø22 × 22 mm, Ø3 bore + Ø17×10 pocket, Ø2 radial hole at z=4.530, dof 0 |
| Tire (×2) | `Бобышка-Вытянуть1 (2)` (`Tire_new`) | Silicone | `CAD/cad/solidcraft/tire/tire.sc` | Done | Ø27/Ø19 × 19 mm (0.5 mm radial stretch fit), dof 0 |
| Joltik logo | `Boss-Extrude3 (2)` | PETG | `CAD/cad/solidcraft/joltik_logo/joltik_logo.sc` | Done | 98 × 15 × 1 mm flat, 113 faces, dof 0; 0.5 mm floor/bridges |
| Logo backing (`Part2`) | `Boss-Extrude1 (3)` | Unspecified | `CAD/cad/solidcraft/logo_backing/logo_backing.sc` | Done | 88 × 3.882 × 6.724 mm, 9 faces, ΔV +5.0e-10 mm³, dof 0; 3 params verified |
| Servo mount | `Cut-Extrude2` | PETG | `CAD/cad/solidcraft/servo_mount/servo_mount.sc` | Done | 48.9 × 25.4 × 18 mm, ΔV +0.077 mm³, dof 0; 0.13 mm CS/bore overlap |
| Charger port | `Fillet5` | PETG | `CAD/cad/solidcraft/charger_port/charger_port.sc` | Done | 57 × 32.180 × 9 mm, 124 faces, dof 0; 0.100 mm / 0.500 mm thin webs |
| Main chassis (`Main_1`) | `Cut-Extrude10` | PETG | `CAD/cad/solidcraft/main_chassis/main_chassis.sc` | Done (native) | 96 × 55.429 × 23.993 mm, 244 faces, ΔV −23.64 mm³ (−0.08%), mean dev 0.0021 mm, 28 sketches dof 0, 26/26 holes, 7 hole params verified |

## Open risks

- `main_chassis` is now 100% native (`build_main_chassis_native.py`), with 2 non-blocking fillet warnings on `left/right_lens_f88_fillet` (`tangent_chain: false`, `~5.5–5.9 mm³` per side vs source spline), omitted R0.55 roof fillet on the shallow front slot (`~1.6 mm³` per side), and `~10.35 mm³` diff where source `f10` has a ~0.73° draft; outline sketches use `fix` constraints (`dof = 0`), so `chassis_depth` does not resize the outer blank.
- Material of `logo_backing` (`Part2^Joltik2.0 Assembly`) and grades/densities of all parts are not stated, so mass is not claimed for any part.
- Charger port has 0.100 mm and 0.500 mm walls between holes and top cutouts (FDM risk with 0.4 mm nozzle).
- Joltik logo has 0.500 mm backing floor and bridges in `O`/`0`.
- Logo backing has thin end lips (`0.155 mm²`) where the R1.5 notches intersect the 60° front slope.
- Servo mount rear left countersink overlaps the servo bore rim by ~0.13 mm (matches source STEP).
- Wheel disc radial hole (Ø2.0 mm, `z = 4.529870 mm`) has no thread modeled; verify against motor shaft flat and tap/grub screw.
- Stray `.bak` files remain in `charger_port/` and `servo_mount/`.
- `compare_step.py` exact STEP xor check is unused (needs `uv`/`build123d`, not installed).
- No new assembly of rebuilt parts has been created yet. *(Resolved 2026-12-20: `CAD/cad/solidcraft/assembly/joltik_v2_assembly.sc` now links all 13 native parts / 18 occurrences; 119 purchased parts and kinematic joints are still pending.)*

## Acceptance

- Each finished part has a bounding box, hole, and outline check against the source.
- A failed check is reported as failed.
- The original archive is unchanged.

## Links

- Daily: [[daily/2026-12-20]]
- Design notes: `CAD/reports/2026-12-20-base-plate-design.md`
