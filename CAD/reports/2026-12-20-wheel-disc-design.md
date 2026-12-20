# Wheel disc (`Sumo_weel`) design before modeling

Date: 2026-12-20
Status: rebuilt and checked

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`
- Body: `NONE` (`Sumo_weel:1`), second placement `NONE (Joltik2.0 Assembly:1/Sumo_weel:2)` (identical geometry)
- Original archive stays read-only. Rebuilt part goes to `CAD/cad/solidcraft/wheel_disc/`.

## Measured size

Measured from the imported STEP body `NONE` and `NONE:2` with `solidcraft-cli`:

| Item | Measured |
| --- | --- |
| Bounding box (assembly axes) | 22.000000 × 22.000000 × 22.000000 mm |
| Outer flange diameter (lips) | Ø22.000 mm, 1.000 mm wide each side |
| Edge chamfers (both outer lips) | 0.500 × 45° (Ø21.000 mm at ends) |
| Tire seat barrel diameter / width | Ø20.000 mm × 19.000 mm |
| Inner counterbore (motor pocket) | Ø17.000 mm × 10.000 mm deep |
| Shaft bore | Ø3.000 mm × 12.000 mm long (through hub) |
| Radial set-screw hole | Ø2.000 mm through, axis perpendicular to wheel axis, centred 4.529870 mm from outer face |
| Logical faces | 13 (5 planes, 6 cylinders, 2 cones) |
| Closed solid | yes |
| Volume | 4710.840420 mm³ |

## Coordinate system for the rebuild

- Origin: centre of the wheel axis on the outer end face (`z = 0`).
- +Z: along the wheel axis, toward the motor pocket end (`z = 22.000 mm`).
- Radial set-screw hole axis: along +X / -X through `(0, 0, set_screw_z)`.
- One parametric part only; the assembly places it twice.

## Process and material

- Process: CNC turning + radial drilling (axisymmetric rim with one cross-hole).
- Material: aluminium. See `journal/decisions/2026-12-20-part-materials.md`. Grade and density are not stated, so mass is not claimed.

## Critical mates

- Ø3.000 mm shaft bore, 12.000 mm long (motor shaft).
- Ø17.000 mm × 10.000 mm counterbore (clears motor body/gearbox face).
- Ø20.000 mm × 19.000 mm barrel with Ø22.000 mm retention lips (silicone tire `Tire_new`, Ø19.000 mm ID — 0.5 mm radial stretch fit, measured 580.407 mm³ overlap in the assembly).
- Ø2.000 mm radial set-screw hole at `z = 4.529870 mm` from outer face.

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X, Y | 22.000 mm | 0.02 mm |
| Bounding box Z (width) | 22.000 mm | 0.02 mm |
| Closed body | yes | — |
| Shaft bore | Ø3.000 mm, depth 12.000 mm | 0.02 mm |
| Counterbore | Ø17.000 mm, depth 10.000 mm | 0.02 mm |
| Tire seat barrel | Ø20.000 mm, width 19.000 mm | 0.02 mm |
| Radial set-screw hole | Ø2.000 mm through, `z = 4.530 mm` | 0.05 mm |
| Volume against STEP | 4710.840420 mm³ | 0.5 mm³ |
| Sketch degrees of freedom | 0 on all sketches | — |
| Parameter rebuild (`width = 24 mm`) | bbox Z = 24.000 mm, closed | 0.02 mm |

Volume is a comparison with the source solid, not a design driver.

## Rebuild

- Design: `CAD/cad/solidcraft/wheel_disc/wheel_disc.sc`
- Build script: `CAD/cad/solidcraft/wheel_disc/wheel_disc.json`
- Body `wheel_disc`, sketch `WheelProfile` (dof 0), features `WheelBody`, `SetScrewHole`, `LipChamfers`

## Check results

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X, Y | 22.000 mm ± 0.02 | 22.000000 × 22.000000 mm | pass |
| Bounding box Z (width) | 22.000 mm ± 0.02 | 22.000000 mm | pass |
| Closed body / faces | yes, 13 | yes, 13 (5 plane, 6 cylinder, 2 cone) | pass |
| Shaft bore | Ø3.000 mm through, depth 22.000 mm | Ø3.000 mm through, depth 22.000 mm | pass |
| Counterbore | Ø17.000 mm, depth 10.000 mm | Ø17.000 mm, depth 10.000 mm | pass |
| Radial set-screw hole | Ø2.000 mm, `z = 4.530 mm`, depth 8.882 mm | Ø2.000 mm, `z = 4.529870 mm`, depth 8.881964 mm | pass |
| Volume against STEP | 4710.840420 mm³ ± 0.5 | 4710.840420 mm³ | pass |
| COM (local) | (-0.032594, 0, 8.236085) mm | (-0.032594, 0, 8.236085) mm | pass |
| Sketch dof | 0 | 0 | pass |
| Parameter rebuild (`width = 24 mm`) | bbox Z 24.000 mm, closed | Z 24.000000 mm, vol 5325.021784 mm³, closed | pass |

## Views

- `CAD/reports/2026-12-20-wheel-disc-iso.png`
- `CAD/reports/2026-12-20-wheel-disc-top.png`
