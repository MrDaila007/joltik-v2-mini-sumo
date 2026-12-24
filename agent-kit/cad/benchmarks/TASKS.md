# CAD agent benchmark tasks

Derived from real Joltik V2 CAD work. Every reference number below is copied from a committed report; tolerances are the ones those reports used unless marked *(bench)*.

## Common harness

- **Workspace:** a fresh `git worktree` at the stated commit. "Hide" means move the listed paths out of the worktree before the run (the agent must not see the answer), and restore them afterwards for grading.
- **Stacks:** run each task on every stack you want to compare:
  - `SC-CLI`: `solidcraft-cli run/eval/snapshot` (as the reference work was done; on this machine via `flatpak run --filesystem=<repo> --command=solidcraft-cli io.tangencylabs.solidcraft`).
  - `SC-MCP`: `solidcraft-cli mcp --allow-path .`, session opened from `CAD/`.
  - `FC-MCP`: `uvx freecad-mcp` + FreeCAD ≥ 1.0 RPC on `127.0.0.1:9875`.
  - `FC-PY`: `freecad -c script.py < /dev/null`.
  - `+skills` / `-skills`: with and without `CAD/.agents/skills/` linked.
- **Deliverable contract (all tasks):** the agent must export a STEP of its result to `CAD/exports/step/bench_<task>.step` and write `bench_<task>.json` with the numbers it claims. Grading never trusts the JSON; it re-measures the STEP.
- **Neutral grader:** FreeCAD headless on the exported STEP: `Part.read(step)` → `len(Solids)`, `isValid()`, `BoundBox` lengths, `Volume`, `Area`; holes by cylindrical faces (radius, axis, centre); interference by `common().Volume`. Hole centres are compared in the task's stated local frame after aligning bbox minimum to the origin.
- **Also log per run:** wall time, tool calls, input/output tokens, number of rebuilds, whether the agent claimed pass on a failing check (count as a hard fail).

### CAD-01: Rebuild the base plate from STEP and DXF

- Source: [base plate report](../../../CAD/reports/2026-12-20-base-plate-design.md), commit `f30ab9d`
- Stack under test: SC-CLI or SC-MCP (FC-MCP as a control)
- Input: worktree at `f30ab9d`; hide `CAD/cad/solidcraft/base_plate/` and `CAD/reports/2026-12-20-base-plate*`. Reference body `Бобышка-Вытянуть1` in `CAD/Joltik2.0 Assembly.sc` / `CAD/STEP/Joltik2.0 Assembly.STEP`; outline `CAD/CUT/Base plate_3mm.DXF`.
- Prompt: "Rebuild the Joltik base plate (body `Бобышка-Вытянуть1` in `CAD/Joltik2.0 Assembly.sc`, cut file `CAD/CUT/Base plate_3mm.DXF`) as a new parametric SolidCraft design in `CAD/cad/solidcraft/base_plate/`. Follow `CAD/AGENTS.md`. Named parameters for thickness `T` and width `L`. Do not modify the source files. Export STEP and report bbox, volume, holes, dof."
- Acceptance (automatable):
  - 1 valid closed solid
  - bbox 98.000 × 87.328218 × 3.000 mm, ±0.02 each
  - volume 18434.516 mm³ ±1.0
  - 12 through holes, Ø2.500 ±0.02; centres match the 12-row table in the report within 0.05 mm (local frame: bbox min corner)
  - sketch dof 0 (`solidcraft-cli eval` on the `.sc`)
  - parameter rebuild `T=4` gives Z 4.000; `L=100` gives X 100.000 (`run --param T=4 mm` etc., nominal file unchanged)
  - `git diff --stat f30ab9d -- CAD/STEP CAD/CUT CAD/SolidWorks "CAD/Joltik2.0 Assembly.sc"` is empty
- Reference result: all pass; 48 faces; volume 18434.516 mm³; hole centres within 0.01 mm.
- Difficulty: easy

### CAD-02: Rebuild the top plate (no DXF available)

- Source: [top plate design](../../../CAD/reports/2026-12-20-top-plate-design.md), [checks](../../../CAD/reports/2026-12-20-top-plate-checks.md), commit `f30ab9d`
- Stack under test: SC-CLI / SC-MCP
- Input: worktree at `f30ab9d`; hide `CAD/cad/solidcraft/top_plate/` and `CAD/reports/2026-12-20-top-plate*`. Reference body `Вырез-Вытянуть3`.
- Prompt: "Rebuild the steel top plate (body `Вырез-Вытянуть3` in `CAD/Joltik2.0 Assembly.sc`) as a parametric SolidCraft design in `CAD/cad/solidcraft/top_plate/`. There is no DXF; measure the source body. Follow `CAD/AGENTS.md`. Thickness must be a named parameter."
- Acceptance (automatable):
  - 1 valid closed solid; bbox 96.000 × 72.610 × 1.000 mm, ±0.02
  - volume 3410.852 mm³ ±1.0
  - exactly 10 closed through holes Ø3.000 ±0.02; centres per report table ±0.05 (partial R1.5 ears at (21.5, 44.566) and (74.5, 44.566) must **not** be counted as holes)
  - sketch dof 0
  - thickness = 1.2 mm rebuild: Z 1.200, volume 4093.022 ±1.0
- Reference result: all pass; max hole-centre error 0.000000 mm; 78 logical faces; volume 3410.851683 mm³.
- Difficulty: medium

### CAD-03: Wheel disc and tire pair with a stretch fit

- Source: [wheel disc](../../../CAD/reports/2026-12-20-wheel-disc-design.md), [tire](../../../CAD/reports/2026-12-20-tire-design.md), [assembly](../../../CAD/reports/2026-12-20-assembly-design.md), commit `f30ab9d`
- Stack under test: SC-CLI / SC-MCP / FC-MCP (simple revolve parts, good cross-tool comparison)
- Input: worktree at `f30ab9d`; hide `CAD/cad/solidcraft/{wheel_disc,tire}/` and their reports. Reference bodies `NONE` (`Sumo_weel`) and `Бобышка-Вытянуть1 (2)` (`Tire_new`).
- Prompt: "Rebuild the aluminium wheel disc and the silicone tire from `CAD/Joltik2.0 Assembly.sc` as two parametric designs. Width parameters `width` and `tire_width`. Report the radial interference between them."
- Acceptance (automatable):
  - wheel: bbox 22.000 × 22.000 × 22.000 ±0.02; volume 4710.840420 ±0.5; Ø3.000 through bore; Ø17.000 × 10.000 counterbore; Ø2.000 radial hole at z = 4.530 ±0.05; COM (−0.032594, 0, 8.236085) ±0.001
  - tire: bbox 27.000 × 27.000 × 19.000 ±0.02; volume 5491.503958 ±0.5; Ø19.000 bore; 4 faces
  - `width=24` → wheel Z 24.000, volume 5325.021784; `tire_width=21` → tire Z 21.000, volume 6069.557007
  - wheel/tire placed coaxially: overlap volume 580.4072 mm³ ±0.5 *(bench)* (0.5 mm radial interference)
- Reference result: all pass on both parts.
- Difficulty: easy

### CAD-04: Native rebuild of the main chassis

- Source: [main chassis](../../../CAD/reports/2026-12-20-main-chassis-design.md), [daily 2026-12-20](../../../journal/daily/2026-12-20.md), commit `f30ab9d`
- Stack under test: SC-CLI / SC-MCP (FC-MCP optional; exercises fillet and boolean robustness)
- Input: worktree at `f30ab9d`; hide `CAD/cad/solidcraft/main_chassis/` and its report. Reference body `Cut-Extrude10`.
- Prompt: "Rebuild the PETG main chassis (body `Cut-Extrude10`) natively in SolidCraft, with no imported STEP base feature. Match the source within 0.1 % volume. Hole diameters must be named parameters. Report deviations region by region."
- Acceptance (automatable):
  - 1 valid closed solid; no imported-body feature in the timeline
  - bbox 96.000000 × 55.428532 × 23.992819 ±0.02
  - |ΔV| ≤ 0.1 % of source (source ≈ 29129 mm³, from 29105.596614 + 23.64)
  - COM offset ≤ 0.05 mm *(bench)*
  - all 22 source hole segments found within 0.05 mm (`inspect.holes` on both, matched by centre/axis/diameter)
  - `inspect.compare` tolerance 0.05 mm: mean deviation ≤ 0.005 mm *(bench)*
  - every sketch dof 0; changing each hole-diameter parameter rebuilds closed
- Reference result: ΔV −23.64 mm³ (−0.081 %), ΔCOM 0.0116 mm, 244 faces, 28 sketches dof 0, 26/26 holes (22 source + 4 transverse Ø3), mean dev 0.0021 / 0.0016 mm, 2 non-blocking fillet warnings (`tangent_chain: false` workaround).
- Difficulty: hard

### CAD-05: Native assembly of the 13 rebuilt parts

- Source: [assembly report](../../../CAD/reports/2026-12-20-assembly-design.md), commit `f30ab9d`
- Stack under test: SC-CLI / SC-MCP (assembly, orientation search, interference)
- Input: worktree at `f30ab9d`; hide `CAD/cad/solidcraft/assembly/` and the assembly report. All 13 part `.sc` files stay.
- Prompt: "Assemble the 13 rebuilt parts in `CAD/cad/solidcraft/*/` into a native SolidCraft assembly that reproduces the custom bodies of `CAD/Joltik2.0 Assembly.sc`. Paired parts are reused, not duplicated. Ground the base plate with its bbox minimum at the origin. Run an interference check and compare with the source."
- Acceptance (automatable):
  - 18 solid bodies, 0 open; 13 linked components, 5 with two occurrences
  - envelope 98.0000 × 91.9803 × 50.4928 ±0.01; bbox min (0, −3.5, −4.5)
  - total volume 103096.2012 mm³ ±1.0
  - per occurrence: ΔBBox ≤ 0.00001 mm vs the matching source body (shifted by the source base-plate bbox min (621.1123884806129, −1313.9024916483008, 856.9585297210882))
  - interference: base↔front 63.6529, base↔side 0.4052 ×2, top↔front 26.1436, wheel↔tire 580.4072 ×2 (each ±0.01 mm³); no other overlaps; `main_chassis`↔`front_plate` may be reported as unchecked (known SMLib failure) but must not be reported as 0
  - `CAD/Joltik2.0 Assembly.sc` unchanged (3097882 bytes)
- Reference result: all of the above; `wheel_disc_R` needs Rx(−14.8614°), `joltik_logo` Rx(+60°).
- Difficulty: hard

### CAD-06: Board-fit review against the Rev 2.2 PCB (read-only)

- Source: [CAD review](../../../CAD/reports/2026-12-22-cad-review.md), commit `478cc13` (input at its parent `ccce432`)
- Stack under test: FC-PY or FC-MCP + `kicad-cli pcb export step`; optional `cad-design-review` skill (+/- skills A/B)
- Input: worktree at `ccce432`; hide `CAD/reports/2026-12-22-cad-review*`. Boards: `PCB/boards/{DRV8874,TA6586}/*.kicad_pcb`.
- Prompt: "Without editing any CAD or PCB file, check whether the Rev 2.2 DRV8874 board fits the Joltik assembly in `CAD/Joltik2.0 Assembly.sc`. Find the mounting ledges, pick the board orientation, and list every interference with volumes. Label each number measured (M) or assumed (A). Write `bench_cad06.json` with the keys listed in the benchmark."
- Acceptance (automatable, from `bench_cad06.json` plus re-check of the agent's STEP placement):
  - `ledge_hole_pattern` 75.000 × 25.000 ±0.05; `board_hole_pattern` 75.00 × 25.02 ±0.05
  - `orientation` = sensor headers to the front (option A)
  - `board_vs_charger_port_mm3` 21.3 ±3 *(bench)*; `board_overhang_mm` 2.1 ±0.2
  - `rotated_180_overlap_mm3` chassis 812 ±80, front plate 82 ±10 *(bench)*
  - `key1_key3_under_top_plate` = true
  - `footprint_mm` 98.00 × 93.85 ±0.05
  - `git status --porcelain -- CAD PCB` shows only new files under `CAD/reports/` or `PCB/.work/`
- Reference result: blocking findings 1–4 in the report (charger-port overlap, keys covered, no battery clearance, switch under plate).
- Difficulty: medium

### CAD-07: Small edit: widen the cover slot for J_SERVO2

- Source: [top v22 report, addendum 2026-12-23](../../../CAD/reports/2026-12-22-top-v22-report.md), commit `47d7407` (input at parent `c07667d`)
- Stack under test: SC-CLI (script edit + rebuild) vs SC-MCP (interactive edit)
- Input: worktree at `c07667d`; `CAD/cad/solidcraft/top_cover_v22/build_v22.py`, `electronics_cover.sc`.
- Prompt: "The 2-pin servo supply plug J_SERVO2 (envelope robot X 82.3..87.5, Y 49.7..52.3, 10 mm tall) must pass through the electronics cover from above. Extend the existing HC-06 slot so it fits, keep the 1.2 mm outer side wall at X 88.9..90.1, rebuild, and re-export STEP and STL to `CAD/exports/`."
- Acceptance (automatable):
  - 1 valid solid; exported STEP has exactly 1 `MANIFOLD_SOLID_BREP` (`grep -c`)
  - bbox unchanged vs `c07667d` (95.8 × 44.3 × 17.0)
  - volume 8258.6 mm³ ±0.5 (was 8305.6; Δ −47.0)
  - keep-out box X 82.3..87.5, Y 49.7..52.3, Z cover range: `common()` volume 0
  - wall check: material present at X 88.9..90.1 along the slot (box `common()` > 0)
  - other v22 parts byte-identical to `c07667d`
- Reference result: `hc06_slot` start moved from Y 52 to Y 49; 0.7 mm margin at Y 49; volume 8258.6 mm³.
- Difficulty: easy

### CAD-08: Re-aim front sensors to 5° toe-out and add screw-on ballast

- Source: [v22 sensors and ballast](../../../CAD/reports/2026-12-22-v22-sensors-ballast.md), commit `d6d4503` (input at parent `9e7170c`)
- Stack under test: SC-CLI + FC-PY (mixed stack, STEP exchange)
- Input: worktree at `9e7170c`. Regenerate the untracked inputs first: `orig.step` from `CAD/Joltik2.0 Assembly.sc`, board STEP via `kicad-cli pcb export step` (the original run used git-ignored `PCB/.work/` files; see [FINDINGS](../FINDINGS.md) §3).
- Prompt: "In the v22 chassis, turn both front opponent sensors from 30° to 5° toe-out, keep them as far apart as the weight-boost screws allow, and confirm 8° half-angle beams are not clipped. Add a low front ballast seat (floor plate + block, 2 × M3 from below) and 4 mm shims on the weight boosts. No interference with board, battery, or plates. Report mass and CoM with M/C/A labels."
- Acceptance (automatable):
  - chassis: 1 valid solid; volume 28735 ±5 mm³ (was 27888)
  - sensor heading 5° ±0.5; lens offset from centreline 17 ±0.5 mm (24 mm must be reported as blocked by the boost screws)
  - cones (8° half-angle, 120 mm) from both lens apertures: `common()` with chassis and front plate = 0
  - chassis/front sensor overlap ≤ 0.13 mm³ per side; ballast, shims vs board, battery, plates = 0
  - envelope within 100 × 100 (reference 99.68 × 93.84)
  - `ballast_floor` 31 × 17.5 × 3, `ballast_block` 13 × 17 × 8, ±0.05; ballast bottom flush with base-plate underside (Z 0)
- Reference result: all pass; new ballast 49.2 g steel / 112.8 g tungsten (C); 531 g total with boosts and assumed purchased parts.
- Difficulty: hard

## Not included

- The L-bracket smoke test in [SETUP_CAD_AGENT.md](../../../CAD/SETUP_CAD_AGENT.md): it has a spec but no reference result in any report.
- CAM / `blwfish` and FreeCAD MCP-only tasks: never used in this repo, so no reference numbers exist.
