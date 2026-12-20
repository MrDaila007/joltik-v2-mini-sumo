# Servo mount design and check report

Date: 2026-12-20
Status: rebuilt and checked

## Source

- Assembly: `CAD/Joltik2.0 Assembly.sc`
- Component: `Servo mount_По умолчанию` (`Servo mount_По умолчанию:1`)
- Body: `Cut-Extrude2`
- Mesh reference only (read-only): `CAD/STL/Servo mount.STL`
- Original archive files (`SolidWorks/`, `STEP/`, `STL/`, `CUT/`) stay read-only.
- Rebuilt parametric part:
  - `CAD/cad/solidcraft/servo_mount/build_servo_mount.py`
  - `CAD/cad/solidcraft/servo_mount/servo_mount.json`
  - `CAD/cad/solidcraft/servo_mount/servo_mount.sc`

## Measured source size

Values below were measured from the imported STEP body `Cut-Extrude2` in `CAD/Joltik2.0 Assembly.sc`. They are not datasheet numbers.

| Item | Measured |
| --- | --- |
| Bounding box | 48.900000 × 25.400000 × 18.000000 mm |
| Volume | 7497.209561 mm³ |
| Surface area | 6399.683881 mm² |
| Faces | 77 logical (35 plane, 38 cylinder, 2 cone, 2 other), 91 kernel |
| Edges / vertices | 211 / 141 logical (262 / 168 kernel) |
| Closed solid | yes |
| Center of mass (local) | (24.901189, 14.788718, 8.607911) mm |
| Main body outer width (X) | 38.900 mm (X = 5.000 to 43.900) |
| Mounting tabs (4 corners) | 5.000 × 5.000 × 2.000 mm (X = 0..5, 43.9..48.9; Y = 0..5, 20.4..25.4) |
| Inner cavity (front opening) | 32.900 × 14.000 mm (X = 8.000..40.900, Z = 2.000..16.000) |
| Outer wall / floor / roof | 3.000 mm sides, 2.000 mm floor and roof |
| Back wall thickness (stepped) | 7.000 mm (Y = 18.4..25.4), 5.000 mm (Y = 20.4..25.4), 3.000 mm (Y = 22.4..25.4) |

## Coordinate system for the rebuild

- Origin: minimum corner of the 48.900 × 25.400 × 18.000 mm bounding box, on the bottom mounting face.
- +X: along the 48.900 mm overall width (across the mounting tabs).
- +Y: along the 25.400 mm depth (from the open front face Y = 0 to the outer back wall Y = 25.400).
- +Z: up from the bottom mounting plane (Z = 0 to top outer face Z = 18.000).
- Mounting plane: XY, bottom face on Z = 0.

## Process and material

- Process: 3D print (`CAD/STL/Servo mount.STL` is the mesh reference; no cut file exists in `CAD/CUT/`).
- Material: PETG (per `journal/decisions/2026-12-20-part-materials.md`).
- Density is not stated in the repository, so mass is not claimed (the `1.29 g/cm³` `Default` density on the imported body is not a verified material property).

## Critical mates and features

1. **Four mounting tab holes (Z-axis, through Z = 0..2.000 mm):**
   - 4 × Ø3.000 mm through holes at (2.500, 2.500), (2.500, 22.900), (46.400, 2.500), (46.400, 22.900) mm.
   - Pitch: 43.900 mm in X, 20.400 mm in Y; 2.500 mm inset from outer tab edges.
   - Fillets: R1.000 mm outer tab vertical corners, R1.000 mm inner tab-to-body vertical corners, R1.000 mm horizontal tab-to-wall step corners.

2. **Main housing and stepped inner cavity:**
   - Outer body spans X = 5.000..43.900 mm, Y = 0..25.400 mm, Z = 0..18.000 mm, with R5.000 mm top outer corner fillets along Y.
   - Inner cavity spans X = 8.000..40.900 mm, Z = 2.000..16.000 mm, with R1.000 mm inside corner fillets along Y.
   - Stepped back wall inside the cavity (measured from Y = 0):
     - Left thick region: X = 8.000..12.960391 mm, back face at Y = 18.400 mm (7.000 mm wall).
     - Center deep pocket: X = 12.960391..29.157081 mm, back face at Y = 22.400 mm (3.000 mm wall).
     - Right shallow pocket: X = 29.157081..35.900 mm, back face at Y = 20.400 mm (5.000 mm wall).
     - Right thick region: X = 35.900..40.900 mm, back face at Y = 18.400 mm (7.000 mm wall).

3. **Floor rounded-rectangle slot (Z-axis, through Z = 0..2.000 mm):**
   - X = 8.649823..16.649823 mm (8.000 mm wide), Y = 4.340615..7.340615 mm (3.000 mm deep), corner radius R1.000 mm.

4. **Back-wall holes and bores (Y-axis):**
   - Left countersunk hole: Ø2.500 mm through Y = 18.4..25.4 (7.000 mm total), countersink Ø5.500 mm × 90° (1.500 mm cone depth) from Y = 25.4, center (X = 10.151949, Z = 8.978963) mm.
   - Right countersunk hole: Ø2.500 mm through Y = 18.4..25.4 (7.000 mm total), countersink Ø5.500 mm × 90° (1.500 mm cone depth) from Y = 25.4, center (X = 38.652170, Z = 8.978963) mm.
   - Servo bore: R6.079217 mm (Ø12.158434 mm) cut 7.000 mm from Y = 25.4 to Y = 18.4, center (X = 18.852060, Z = 9.000) mm. Cuts through the 3.000 mm center wall, intersects the adjacent Ø5.600 mm bore, and cuts a small crescent through the X = 12.960391 mm pocket step.
   - Adjacent bore: Ø5.600 mm (R2.800 mm) through Y = 22.4..25.4 (3.000 mm deep), center (X = 24.852060, Z = 9.000) mm.
   - Counterbored hole: Ø3.000 mm through Y = 20.4..25.4 (5.000 mm deep), counterbore Ø6.000 mm × 2.000 mm deep from Y = 20.4 (inside the cavity), center (X = 32.527081, Z = 8.978963) mm.

## Feature tree

All 11 sketches are fully constrained (`dof = 0`). All fillets are placed at the end of the timeline:

1. `MainBodyProfile` / `MainBodyExtrude` (XZ rectangle, +Y `depth`)
2. `MountingTabsProfile` / `MountingTabsExtrude` (XY four corner tabs, +Z `tab_t`, join)
3. `MainCavityProfile` / `MainCavityCut` (XZ rectangle, +Y `depth - back_wall_thick`)
4. `DeepPocketProfile` / `DeepPocketCut` (XZ rectangle, +Y `depth - min_wall_thick`)
5. `ShallowPocketProfile` / `ShallowPocketCut` (XZ rectangle, +Y `depth - mid_wall_thick`)
6. `FloorSlotProfile` / `FloorSlotCut` (XY rectangle, +Z `floor_t`)
7. `ServoBoreProfile` / `ServoBoreCut` (XZ circle at Y = `depth`, -Y `back_wall_thick`)
8. `AdjacentBoreProfile` / `AdjacentBoreCut` (XZ circle at Y = `depth`, -Y `min_wall_thick`)
9. `TabHolePoints` / `TabMountHoles` (4 × Ø3.000 mm)
10. `CountersunkHolePoints` / `BackCountersunkHoles` (2 × Ø2.500 mm, CS Ø5.500 × 90°)
11. `CounterboreHolePoint` / `BackCounterboreHole` (1 × Ø3.000 mm, CB Ø6.000 × 2.000 from Y = 20.4)
12. `OuterTopFillets` (R5.000 mm)
13. `TabVerticalFillets` (R1.000 mm, 12 edges)
14. `TabStepFillets` (R1.000 mm, 4 edges)
15. `FloorSlotCornerFillets` (R1.000 mm, 4 edges)
16. `CavityCornerFillets` (R1.000 mm, 4 edges)

## Check results

| Check | Expected (source) | Measured (rebuilt) | Status |
| --- | --- | --- | --- |
| Bounding box X | 48.900 mm | 48.900000 mm | PASS |
| Bounding box Y | 25.400 mm | 25.400000 mm | PASS |
| Bounding box Z | 18.000 mm | 18.000000 mm | PASS |
| Closed solid | yes | yes (1 body, 1 shell) | PASS |
| Logical faces | 77 (35 plane, 38 cyl, 2 cone, 2 other) | 73 (35 plane, 36 cyl, 2 cone) | NOTE (see below) |
| Kernel faces | 91 | 74 | NOTE (fewer splits) |
| Tab mounting holes | 4 × Ø3.000 mm through Z = 0..2.000 | 4 × Ø3.000 mm through Z = 0..2.000 | PASS |
| Tab hole centers | (2.5, 2.5), (2.5, 22.9), (46.4, 2.5), (46.4, 22.9) | exact match | PASS |
| Countersunk holes | 2 × Ø2.500 mm, CS Ø5.500 × 90° from Y = 25.4 | 2 × Ø2.500 mm (Y = 18.4..23.9) + 2 merged 45° cones (apex Y = 22.65, areas 26.488 & 26.657 mm²) | PASS |
| Servo bore | R6.079217 mm, Y = 18.4..25.4, (18.852060, 9.000) | R6.079217 mm, Y = 18.4..25.4, (18.852060, 9.000), area diff < 0.01 mm² | PASS |
| Adjacent bore | Ø5.600 mm, Y = 22.4..25.4, (24.852060, 9.000) | Ø5.600 mm, Y = 22.4..25.4, (24.852060, 9.000) | PASS |
| Counterbored hole | Ø3.000 mm through (5.0), CB Ø6.000 × 2.000 from Y = 20.4, (32.527081, 8.978963) | Ø3.000 mm through (5.0), CB Ø6.000 × 2.000 from Y = 20.4, (32.527081, 8.978963) | PASS |
| Floor slot | 8.000 × 3.000 mm, R1.000 mm corners, Z = 0..2.000 | exact match (see fillet note below) | PASS |
| Volume vs STEP | 7497.210 mm³ (±5.0 mm³) | 7497.287 mm³ (+0.077 mm³, +0.001%) | PASS |
| Surface area vs STEP | 6399.684 mm² | 6399.685 mm² (+0.001 mm²) | PASS |
| COM vs STEP (local) | (24.901, 14.789, 8.608) mm (±0.05 mm) | (24.901, 14.789, 8.608) mm (max diff 0.00017 mm) | PASS |
| Sketch DOF | `dof == 0` for all 11 sketches | `dof == 0` for all 11 sketches | PASS |
| Timeline errors / warnings | none | none | PASS |
| Parameter rebuild (`width=54.9mm`, `height=22.0mm`) | bbox 54.9 × 25.4 × 22.0 mm, closed, no errors | bbox 54.900 × 25.400 × 22.000 mm, closed, vol 10080.597 mm³, 0 errors | PASS |

Volume and COM are comparisons against the source solid, not design drivers.

## Visual checks

Snapshots generated via `solidcraft-cli snapshot` and inspected:

- Isometric: `CAD/reports/2026-12-20-servo-mount-iso.png` — confirms outer R5 fillets, inner R1 cavity fillets, 4 rounded mounting tabs with step fillets, 4 × Ø3 mm mounting holes, and the floor slot location.
- Top: `CAD/reports/2026-12-20-servo-mount-top.png` — confirms symmetric footprint and tab hole placement.
- Back: `CAD/reports/2026-12-20-servo-mount-back.png` — confirms both 90° countersunk holes (including the slight rim overlap with the servo bore), the R6.079 mm servo bore, and the intersecting Ø5.6 mm bore.
- Front: `CAD/reports/2026-12-20-servo-mount-front.png` — confirms stepped back wall inside the cavity, the crescent where the servo bore breaks through the X = 12.960 mm step, and the Ø6.0 × 2.0 mm counterbore on the inner Y = 20.4 mm face.

## Open risks and differences

1. **Floor-slot fillet interaction (+0.077 mm³ / +0.001%, 3 faces):** In the imported STEP body, the left edge of the floor slot (`X = 8.649823`) interrupts the R1.0 mm left-floor cavity fillet (`X = 8.0..9.0`). SolidWorks produced two small spline transition faces (`f79`, `f81`) and a shifted cylinder (`f80`, center Z = 2.936683) meeting the slot wall cleanly at Z = 2.000 mm. The SolidCraft rebuild uses a standard R1.0 mm fillet cylinder centered at `(9.0, 3.0)`, so the slot edge rises to `Z = 2.063 mm`.
2. **Face splitting / `inspect.holes` reporting:** The rebuilt body has fewer split faces (73 logical / 74 kernel vs 77 / 91 in the imported STEP). In particular, each 90° countersink cone is a single 360° cone face rather than two 180° halves, so `inspect.holes` reported `h2` and `h5` as standalone Ø2.5 mm cylinders starting at Y = 23.9 mm (`depth = 5.5 mm`, `cs = None`) instead of attaching the cone. Both cone faces are verified in `model.faces` (half-angle 45.0°, apex Y = 22.65 mm, areas 26.488 mm² and 26.657 mm², matching source 26.488 mm² and 26.658 mm²).
3. **Asymmetric / non-round source coordinates:** Preserved verbatim from `Cut-Extrude2` rather than rounded or guessed: `cs1_x = 10.151949`, `cs2_x = 38.652170`, `cs_z = cb_z = 8.978963` (0.021 mm below `servo_bore_z = 9.0`), `pocket_x1 = 12.960391`, `pocket_x2 = 29.157081`, `slot_x_min = 8.649823`, `slot_y_min = 4.340615`, `servo_bore_r = 6.079217`.
4. **Countersink / servo bore rim overlap:** On the back face `Y = 25.4`, the left countersink outer rim (`10.152 + 2.750 = 12.902 mm`) slightly overlaps the servo bore edge (`18.852 - 6.079 = 12.773 mm`) by ~0.129 mm, matching the source geometry. Verify fastener head clearance on the physical PETG print.
5. **Material density and mass:** PETG density is not stated in the repository, so no mass is claimed.
6. **Printability / mating clearances:** Not checked against the physical servo datasheet or printed test piece. 3D print tolerances on the Ø2.5 mm, Ø3.0 mm, and servo bores should be verified on a test print before production use.
