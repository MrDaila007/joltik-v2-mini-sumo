# Top plate rebuild checks

Date: 2026-12-20
Source body: `Вырез-Вытянуть3` in `CAD/Joltik2.0 Assembly.sc`
Rebuilt design: `CAD/cad/solidcraft/top_plate/top_plate.sc`

| Check | Expected | Measured | Result |
| --- | --- | --- | --- |
| Bounding box X | 96.000 mm ± 0.02 | 96.000000 mm | pass |
| Bounding box Y | 72.610 mm ± 0.02 | 72.609933 mm | pass |
| Thickness | 1.000 mm ± 0.02 | 1.000000 mm | pass |
| Closed through holes | 10 × Ø3.000 mm | 10 × Ø3.000000 mm | pass |
| Hole centres | source centres ± 0.05 mm | max error 0.000000 mm | pass |
| Closed body | yes | yes | pass |
| Volume | 3410.852 mm³ ± 1.0 | 3410.851683 mm³ | pass |
| Logical faces | 78 | 78 | pass |
| Sketch dof | 0 | 0 | pass |

Nothing still fails. The source assembly was not saved.
