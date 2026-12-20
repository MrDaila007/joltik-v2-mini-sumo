# Motor bracket rebuild check

Date: 2026-12-20
Design: `CAD/cad/solidcraft/motor_bracket/motor_bracket.sc`
Build script: `CAD/cad/solidcraft/motor_bracket/motor_bracket.json`
Generator: `CAD/cad/solidcraft/motor_bracket/build_motor_bracket.py`

## Source

- Assembly body `Скругление3`, component `Motor bracket_По умолчанию`
- Remeasured size: 20.000000 × 30.567322 × 15.000000 mm
- Remeasured volume: 2971.337259 mm³
- Closed, 92 logical faces, 4 × Ø2.500 mm through holes
- Second placement has the same size and volume and was not rebuilt

## Rebuild

- Parametric sketches `BracketProfile` and `HolePoints`, both dof 0
- Named parameters drive width, depth, height, flange, cradle, holes, and fillets
- Features: `BracketExtrude`, `MountHoles`, `SideOutlineRounds`, `ProfileRounds`, `HoleRounds`
- Body `motor_bracket`, closed, 96 faces
- Rebuilt size: 20.000000 × 30.567322 × 15.000000 mm
- Rebuilt volume: 2971.337254 mm³
- Inner ceiling meets the bore sharply on the midplane, matching the source section
- Source hole rounds are on the top edges only; the rebuild matches that

## Checks

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X | 20.000000 mm ± 0.02 | 20.000000 mm | pass |
| Bounding box Y | 30.567322 mm ± 0.02 | 30.567322 mm | pass |
| Bounding box Z | 15.000000 mm ± 0.02 | 15.000000 mm | pass |
| Closed body | yes | yes | pass |
| Hole count and diameter | 4 × 2.500 mm through | 4 × 2.500 mm through | pass |
| Hole 1 centre | 3.250000, 2.375633 mm ± 0.05 | 3.250000, 2.375633 mm | pass |
| Hole 2 centre | 3.250000, 28.191689 mm ± 0.05 | 3.250000, 28.191689 mm | pass |
| Hole 3 centre | 16.750000, 2.375633 mm ± 0.05 | 16.750000, 2.375633 mm | pass |
| Hole 4 centre | 16.750000, 28.191689 mm ± 0.05 | 16.750000, 28.191689 mm | pass |
| Hole depth from top round | 2.802307 mm ± 0.02 | 2.802306 mm | pass |
| Bore radius | 8.066667 mm ± 0.02 | 8.066667 mm | pass |
| Volume against source | 2971.337259 mm³ ± 5.0 | 2971.337254 mm³ | pass |
| Sketch degrees of freedom | 0 | BracketProfile 0, HolePoints 0 | pass |
| Parameter rebuild, width 21 mm | bbox X 21 mm, closed | X 21.000000 mm, closed | pass |

## Views

- `CAD/reports/2026-12-20-motor-bracket-iso.png`
- `CAD/reports/2026-12-20-motor-bracket-top.png`

## Remaining

No geometry check failed. The motor bracket is a PETG print. Density is not stated, so mass is not claimed.
