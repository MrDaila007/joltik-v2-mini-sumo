# CAD agent toolkit: findings from real use

Scope: the CAD stack set up in `CAD/` on 2026-12-20 (SolidCraft MCP, FreeCAD MCP, the disabled `blwfish` CAM MCP, the skills in `CAD/.agents/skills/`, the scripts in `CAD/scripts/`) and how it was actually used for the Joltik V2 redraw (2026-12-20) and the v2.2 packaging work (2026-12-22 to 2026-12-23).

Evidence base: committed reports, build scripts, journal, git log, and this machine's state on 2026-12-23. Agent transcripts for the 2026-12-20 redraw are **not on this machine** (the only Claude Code transcripts here mention `solidcraft-cli mcp` in setup text, not tool calls). Claims about *how* the agent drove a tool therefore come from what the reports and scripts say. Labels: **[V]** verified in repo or on this machine, **[R]** stated in a report but not re-checked here, **[U]** unverified or inferred.

## 1. Headline

- Real work ran through **`solidcraft-cli` batch commands and `freecad -c` Python scripts**, not through MCP tool calls. No report, script, or journal entry records an `mcp__solidcraft__*` or `mcp__freecad__*` call. [V] Sources: [charger port](../../CAD/reports/2026-12-20-charger-port-design.md) (line 139: "All checks were run via `solidcraft-cli` (`eval`, `run --param-check strict`, `inspect.holes`, `model.faces`, and `snapshot`)"), [build_v22.py](../../CAD/cad/solidcraft/top_cover_v22/build_v22.py), [check_v22.py](../../CAD/cad/solidcraft/assembly_v22/check_v22.py).
- The pattern that worked: **Python emits a JSON command list, then `solidcraft-cli run <json> [--in base.sc] [--param k=v] --save x.sc --out x.step --out x.stl`**. The JSON is committed next to the `.sc`, so every part can be rebuilt from text. [V] [build_assembly.py](../../CAD/cad/solidcraft/assembly/build_assembly.py), [build_main_chassis_native.py](../../CAD/cad/solidcraft/main_chassis/build_main_chassis_native.py).
- Measurement-driven acceptance worked very well: 13/13 parts matched the source STEP bodies on bbox, holes, volume, and sketch dof, most at 0.0000 mm³ volume delta. [R] [redraw plan](../../journal/plans/2026-12-20-solidcraft-redraw.md), [assembly](../../CAD/reports/2026-12-20-assembly-design.md).

## 2. SolidCraft (CLI and MCP)

What worked:
- `solidcraft-cli eval` on the imported assembly plus `model.faces`, `model.edges`, `inspect.holes` gave exact reference numbers for each body before modeling. [R] [top plate](../../CAD/reports/2026-12-20-top-plate-design.md), [weight boost](../../CAD/reports/2026-12-20-weight-boost-design.md)
- `run --param-check strict` and `parameters.change` inside `run` tested parameter rebuilds without overwriting the nominal `.sc`. [R] [charger port](../../CAD/reports/2026-12-20-charger-port-design.md), [main chassis](../../CAD/reports/2026-12-20-main-chassis-design.md)
- `inspect.compare` (point sampling, 0.05 mm tolerance) replaced the planned exact STEP XOR and gave mean deviation 0.0021 / 0.0016 mm on the main chassis. It also resolved ambiguous part orientations in the assembly (`wheel_disc_R` Rx −14.8614°, max deviation 1.9892 → 0.0120 mm). [R] [main chassis](../../CAD/reports/2026-12-20-main-chassis-design.md), [assembly](../../CAD/reports/2026-12-20-assembly-design.md)
- `inspect.interference` reproduced the source assembly's 6 overlaps to 0.0001 mm³. [R] [assembly](../../CAD/reports/2026-12-20-assembly-design.md)
- `component.insert_design` with `reuse: true` gave 18 occurrences from 13 linked files; first inserted component is grounded automatically, so insert order matters. [V] [build_assembly.py](../../CAD/cad/solidcraft/assembly/build_assembly.py) (comment at line 62)
- `solidcraft-cli snapshot` produced the review PNGs. [R] [servo mount](../../CAD/reports/2026-12-20-servo-mount-design.md)

Gotchas and workarounds:
- **SMLib boolean failures.** `main_chassis` ↔ `front_plate` interference fails with `split_intersecting_proto_edges` / `proto edge is deleted`, in both native and source assemblies; the pair stays "unchecked". [R] [assembly](../../CAD/reports/2026-12-20-assembly-design.md)
- **Fillet failure.** `tangent_chain: true` gave "corner edge computation failure" on the lens fillet; workaround `tangent_chain: false`, leaving ~5.5–5.9 mm³ per side vs source. [R] [main chassis](../../CAD/reports/2026-12-20-main-chassis-design.md)
- **`inspect.holes` false positives.** Concave R1.5 fillet reported as a Ø3 hole (charger port); R1.5 opening ears tagged as holes (top plate). Cross-check with face counts or a picture. [R] [charger port](../../CAD/reports/2026-12-20-charger-port-design.md), [top plate](../../CAD/reports/2026-12-20-top-plate-design.md)
- **Face counts differ from source** (front plate 31 vs 33, motor bracket 96 vs 92, servo mount 73 vs 77) because the kernel splits faces differently; volume and holes still match. Face count is a weak acceptance metric. [R] [front plate](../../CAD/reports/2026-12-20-front-plate-design.md), [plan](../../journal/plans/2026-12-20-solidcraft-redraw.md)
- **Assembly links become absolute paths** inside the saved `.sc`, even when relative paths were given. Moving the repo may break links. [R] [assembly](../../CAD/reports/2026-12-20-assembly-design.md)
- **`fix` constraints give dof 0 but kill parametrics.** The native chassis outline uses `fix`, so `chassis_depth` moves holes but not the outline. dof 0 is not proof of a useful parametric model. [R] [plan](../../journal/plans/2026-12-20-solidcraft-redraw.md)
- **v22 parts are not parametric.** Dimensions are literal values in Python; only deck thickness is a named parameter. This contradicts the AGENTS.md "named parameters" rule. [R] [top v22 report](../../CAD/reports/2026-12-22-top-v22-report.md)
- **Version skew.** Setup docs say SolidCraft 0.67.1 at `/usr/bin/solidcraft-cli`; this machine has only flatpak `io.tangencylabs.solidcraft` 0.66.0 and no `solidcraft-cli` on PATH. 0.66.0 warns "saved by a newer SolidCraft (format 95, reads up to 93)" and skips `records_blob` fields. [V] (`flatpak list`, `which`), [CAD review](../../CAD/reports/2026-12-22-cad-review.md)
- **Flatpak workaround.** v22 scripts call `flatpak run --filesystem=<repo> --command=solidcraft-cli io.tangencylabs.solidcraft`; the sandbox needs the explicit filesystem grant. The MCP configs still call bare `solidcraft-cli`, so **the configured `solidcraft` MCP server cannot start on this machine**. [V] [build_v22.py](../../CAD/cad/solidcraft/top_cover_v22/build_v22.py) line 11, [`.mcp.json`](../../CAD/.mcp.json)
- **Ports.** Docs disagree with the original request: SolidCraft MCP is stdio; `--control 7878` only for a live window; without it the app listens on `127.0.0.1:27878` if "Let AI agents connect" is on. Live-window mode was never exercised in any report. [R/U] [SETUP_CAD_AGENT.md](../../CAD/SETUP_CAD_AGENT.md)
- **`--allow-path .`** requires opening the session from `CAD/`; otherwise writes may be denied and the root PCB MCP servers may be picked up instead. Not observed failing in reports. [U] [AGENTS.md](../../CAD/AGENTS.md)
- **`.sc.bak` litter.** `run --save` leaves `.bak` files next to outputs (`assembly_v22`, `ballast_v22`, `chassis_v22`); the plan lists stray `.bak` files as an open item. [V] `ls CAD/cad/solidcraft/*_v22/`, [plan](../../journal/plans/2026-12-20-solidcraft-redraw.md)

## 3. FreeCAD and FreeCAD MCP

- **FreeCAD MCP (`neka-nat`) was never used.** On 2026-12-20 FreeCAD and uv were not installed; now FreeCAD **0.19** is at `/usr/bin/freecad` (setup requires 1.0+) and the FreeCADMCP addon is not in any user `Mod` folder. No report mentions the RPC server on 9875. [V] (`freecadcmd --version`, `ls ~/.local/share/FreeCAD/Mod`), [SETUP_CAD_AGENT.md](../../CAD/SETUP_CAD_AGENT.md)
- **FreeCAD headless scripts did the heavy checks.** Interference with boards and purchased parts, beam-cone clipping, mass/CoM, charger-port cut studies: `freecad -c script.py < /dev/null` (stdin redirect so the console exits). [V] [check_v22.py](../../CAD/cad/solidcraft/assembly_v22/check_v22.py), [mass_v22.py](../../CAD/cad/solidcraft/assembly_v22/mass_v22.py), [CAD review](../../CAD/reports/2026-12-22-cad-review.md)
- **Routing rule worked as intended:** charger-port study used FreeCAD because it cuts the imported solid; SolidCraft was not used. [R] [charger port redesign](../../CAD/reports/2026-12-22-charger-port-redesign.md)
- **STEP exchange is the glue.** SolidCraft assembly → STEP → FreeCAD booleans; boards via `kicad-cli pcb export step`; board STEP back into SolidCraft via `file.insert_step`. Worked, but checks then live on untracked files. [V] [build_v22_assembly.py](../../CAD/cad/solidcraft/assembly_v22/build_v22_assembly.py), [CAD review](../../CAD/reports/2026-12-22-cad-review.md)
- **Fragile check scripts:** hardcoded absolute repo path (`/media/user/D/Robots/...`), hardcoded solid indices into `orig.step` (`CUSTOM = {0, 1, 2, ...}`, `67 <= i <= 118`), and inputs under git-ignored `PCB/.work/` (`orig.step`, `asm_v22.step`, board STEP). The v22 results cannot be re-run from a clean clone. [V] [check_v22.py](../../CAD/cad/solidcraft/assembly_v22/check_v22.py), [make_front_sensors.py](../../CAD/cad/solidcraft/assembly_v22/make_front_sensors.py), `git check-ignore PCB/.work/cadrev/orig.step`
- **`blwfish` CAM MCP:** disabled in all configs, never enabled, no CAM output exists. [V] [`.mcp.json`](../../CAD/.mcp.json)

## 4. Skills: used vs not used

No report, script, or journal entry cites a CAD skill by name, and no transcript on this machine records a `Skill` call for one. Local transcripts contain only two path mentions of `cad-design-review/SKILL.md` (setup context). So skill use is **unproven for all 12**. What the reports show is that the *rules in `CAD/AGENTS.md`* were followed (Design Before Modeling sections, bbox/volume/holes/dof tables, screenshots, M/A labels).

| Skill | Evidence of use | Verdict |
| --- | --- | --- |
| `solidcraft-modeling`, `-editing`, `-checking` | Commands used (`eval`, `run`, `inspect.*`, `parameters.change`, `snapshot`) match what these skills teach; not cited | [U] probably consulted, unproven |
| `solidcraft-reporting` | Reports are hand-structured per AGENTS.md, not skill templates | [U] |
| `solidcraft-sheetmetal` | Steel plates were rebuilt as flat extrudes, no sheet-metal features | not used |
| `solidcraft-mechanisms` | Assembly has 0 joints | not used |
| `solidcraft-plugins` | none | not used |
| `freecad-user`, `-power-user`, `-developer` | FreeCAD used only via raw `Part` scripts | [U] not used |
| `cad-design-review` | 2026-12-22 review covers rules, fits, access, DFM but does not cite it | [U] |
| `mechanical-ai-skill` | No `deck_only` / `needs_input` statuses anywhere | not used |

Sources: [AGENTS.md](../../CAD/AGENTS.md), [CAD review](../../CAD/reports/2026-12-22-cad-review.md), [assembly](../../CAD/reports/2026-12-20-assembly-design.md).

## 5. Scripts in `CAD/scripts/`

| Script | Status |
| --- | --- |
| `check_cad_env.sh` | Works as a status print; looks for `solidcraft-cli` on PATH, so it reports MISSING with the flatpak install. [V] |
| `check_solidcraft_design.sh` | Thin wrapper over `solidcraft-cli eval`; fails here (no `solidcraft-cli` on PATH). No report cites it. [V] |
| `check_mesh.py` | Needs `trimesh`; no report cites it. A non-manifold vertex in the v22 chassis STL was found by other means. [V/R] [v22 sensors](../../CAD/reports/2026-12-22-v22-sensors-ballast.md) |
| `freecad_doc_query.py` | Search over `CAD/data/freecad_doc_index.json`; no evidence of use. [U] |
| `install_freecad_addon.sh` / `.ps1`, `redeploy_cad_agent.sh` | Addon not installed on this machine, so not run here or failed silently. [V] |
| `compare_step.py` (referenced) | Never run: needs `uv` + `build123d`. `inspect.compare` was the substitute. [R] [main chassis](../../CAD/reports/2026-12-20-main-chassis-design.md) |

## 6. Screenshot vs measure

- Numbers drove every pass/fail decision; pictures were used to catch orientation errors (logo Rx +60°, cutouts aligned). [R] [assembly](../../CAD/reports/2026-12-20-assembly-design.md)
- Screenshots are weak at assembly scale: the J_SERVO2 cover opening "is not visible at that scale" in the re-rendered iso. [R] [top v22 report](../../CAD/reports/2026-12-22-top-v22-report.md) (addendum)
- Measured vs assumed labelling (M/A/C) was the most useful reporting habit: it kept assumed module boxes and densities from becoming "facts". [R] [CAD review](../../CAD/reports/2026-12-22-cad-review.md)

## 7. Open gaps and risks

1. The configured MCP servers were never used for real work; MCP vs CLI quality and token cost are unmeasured. Benchmarks should run both.
2. `solidcraft` MCP command fails on this machine (flatpak only). Fix the config or add a wrapper before benchmarking.
3. FreeCAD 0.19 is below the documented 1.0 minimum; FreeCAD MCP addon not installed.
4. v22 checks are not reproducible from git (untracked inputs, absolute paths, index-based body selection).
5. Purchased parts (119 bodies) never entered the native assembly; mass budget rests on assumed densities and part masses (373 g custom estimate; 531 g with assumed purchased parts). [R] [CAD review](../../CAD/reports/2026-12-22-cad-review.md), [v22 sensors](../../CAD/reports/2026-12-22-v22-sensors-ballast.md)
6. Skills are vendored at fixed SHAs with no usage signal; 4–6 of 12 look dead weight for this project.
7. Agent token use and tool-call counts were never logged; no baseline exists. [U]
