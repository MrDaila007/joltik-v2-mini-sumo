# Tire (`Tire_new`) design before modeling

Date: 2026-12-20
Status: rebuilt and checked

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`
- Body: `Бобышка-Вытянуть1 (2)` (`Tire_new_По умолчанию:1`), second placement `Бобышка-Вытянуть1 (2) (Joltik2.0 Assembly:1/Tire_new_По умолчанию:2)` (identical geometry)
- Original archive stays read-only. Rebuilt part goes to `CAD/cad/solidcraft/tire/`.

## Measured size

Measured from the imported STEP body `Бобышка-Вытянуть1 (2)` with `solidcraft-cli`:

| Item | Measured |
| --- | --- |
| Outer diameter | Ø27.000 mm |
| Inner diameter | Ø19.000 mm |
| Width | 19.000 mm |
| Radial wall thickness | 4.000 mm |
| Bounding box | 27.000000 × 27.000000 × 19.000000 mm |
| Logical faces | 4 (2 planes, 2 cylinders) |
| Closed solid | yes |
| Volume | 5491.503958 mm³ |

## Coordinate system for the rebuild

- Origin: centre of the bore on one flat end face (`z = 0`).
- +Z: along the tire axis (`z = 19.000 mm`).
- Mounting plane: XY.
- One parametric part only; the assembly places it twice.

## Process and material

- Process: cast / extruded / cut silicone sleeve.
- Material: silicone. See `journal/decisions/2026-12-20-part-materials.md`. Density is not stated, so mass is not claimed.

## Critical mates

- Ø19.000 mm ID × 19.000 mm width fits over `Sumo_weel` Ø20.000 mm × 19.000 mm barrel (0.5 mm radial stretch fit; source assembly reports 580.407 mm³ overlap, consistent with nominal silicone interference).
- Outer diameter Ø27.000 mm.

## Checks before build

| Check | Expected | Tolerance |
| --- | --- | --- |
| Bounding box X, Y | 27.000 mm | 0.02 mm |
| Bounding box Z (width) | 19.000 mm | 0.02 mm |
| Closed body | yes | — |
| Inner bore | Ø19.000 mm through, depth 19.000 mm | 0.02 mm |
| Logical faces | 4 | — |
| Volume against STEP | 5491.503958 mm³ | 0.5 mm³ |
| Sketch degrees of freedom | 0 | — |
| Parameter rebuild (`tire_width = 21 mm`) | bbox Z = 21.000 mm, closed | 0.02 mm |

Volume is a comparison with the source solid, not a design driver.

## Rebuild

- Design: `CAD/cad/solidcraft/tire/tire.sc`
- Build script: `CAD/cad/solidcraft/tire/tire.json`
- Body `tire`, sketch `TireProfile` (dof 0), feature `TireExtrude`

## Check results

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X, Y | 27.000 mm ± 0.02 | 27.000000 × 27.000000 mm | pass |
| Bounding box Z (width) | 19.000 mm ± 0.02 | 19.000000 mm | pass |
| Closed body / faces | yes, 4 | yes, 4 (2 plane, 2 cylinder) | pass |
| Inner bore | Ø19.000 mm through, depth 19.000 mm | Ø19.000 mm through, depth 19.000 mm | pass |
| Volume against STEP | 5491.503958 mm³ ± 0.5 | 5491.503958 mm³ | pass |
| Sketch dof | 0 | 0 | pass |
| Parameter rebuild (`tire_width = 21 mm`) | bbox Z 21.000 mm, closed | Z 21.000000 mm, vol 6069.557007 mm³, closed | pass |

## Views

- `CAD/reports/2026-12-20-tire-iso.png`
- `CAD/reports/2026-12-20-tire-top.png`
