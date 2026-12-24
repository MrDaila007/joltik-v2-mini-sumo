# PCB agent toolkit: findings from the Joltik V2 work (2026-12-20 to 2026-12-23)

Evidence base: PCB reports, journals, `.remember` notes and `git log -- PCB` (90 commits) in this repository. Every item links to its source; paths are relative to `agent-kit/pcb/`. **[U]** = unverified or thin evidence. Nothing here was re-measured for this note.

## 1. Headline

- The real boards (Rev 2.1 and Rev 2.2, TA6586 and DRV8874, 4 layers) reached DRC 0 errors / 0 unconnected / 0 parity, but the **KiCad MCP server was not used on them**. The only evidence of MCP use is the `led_3v3` smoke board. Placement, routing, teardrops and checks ran through `kicad-cli`, pcbnew Python and one-off scripts in git-ignored `.work/` folders. Sources: [skill-test](../../PCB/reports/review/skill-test.md), [TA6586 routing](../../PCB/reports/review/2026-12-20-rev21-ta6586-routing.md), [Rev 2.2 TA6586 layout](../../PCB/reports/review/2026-12-22-rev22-layout-TA6586.md).
- Freerouting helped only for the remaining signal nets after hand or script routing of power. In Rev 2.2 it hung or its output was rejected on both boards. Custom grid and rip-up routers (`eng.py`, `pf.cpp`, `router.py`) did the hard nets. **They are not in git.**
- Independent verification sub-agents found real bugs (panel, CPL, zone fill in exports), but three verification passes in a row marked a broken panel as PASS (section 2.6).

## 2. Tool by tool

### 2.1 KiCad MCP (mixelpixx/KiCAD-MCP-Server 2.10.0, `PCB/scripts/kicad-mcp.sh`)

| Worked | Did not work / gotcha |
| --- | --- |
| Handshake OK on the SWIG backend. Tool count is 261 in [mcp-check.json](../../PCB/reports/review/mcp-check.json); [environment.md](../../PCB/docs/environment.md) says 260 (doc drift) | `search_symbols` timed out after 30 s; `list_symbol_pins` was used instead ([environment.md](../../PCB/docs/environment.md)) |
| Built the smoke schematic and board: 4 footprints, 30×20 mm, ERC 0, DRC 0 ([smoke-test.json](../../PCB/reports/review/smoke-test.json)) | `route_pad_to_pad` made crossings and shorts. The board was re-routed by `scripts/repair_smoke_route.py` ([environment.md](../../PCB/docs/environment.md)) |
| `search_footprints LED_0603` found `LED_SMD:LED_0603_1608Metric` | `get_board_info` gave 30.1×20.1 mm against 30.0×20.0 from the analyser ([skill-test](../../PCB/reports/review/skill-test.md)) |
| Opening a project that the GUI had not opened worked over SWIG | After any edit on disk, reopen the project in MCP before the next MCP save ([PCB/AGENTS.md](../../PCB/AGENTS.md), repeated in [TA6586 routing](../../PCB/reports/review/2026-12-20-rev21-ta6586-routing.md)) |
| | `KICAD_PYTHON` must be a shell wrapper that runs Flatpak Python with pcbnew. The `KICAD10_*_DIR` variables are set inside it ([tools-deploy.md](../../PCB/docs/tools-deploy.md)) |
| | The old `.remember` note says MCP did not start without `.venv` in `KiCAD-MCP-Server`. Fixed by updating to `1dc76a1` ([today-2026-12-20](../../.remember/today-2026-12-20.done.md)) |
| | `kicad-mcp.sh` had to resolve `node` before `pcb-env.sh` changed PATH (commit `2cbce2c`) |
| | Only one MCP may write to KiCad. `tylerwagler/KiCad-MCP` was not installed ([001-skill-priority](../../PCB/docs/design-decisions/001-skill-priority.md)) |

**Not proven:** that MCP can place or route a board of the real size (about 130 parts, 4 layers). There is no evidence either way.

### 2.2 kicad-cli (Flatpak 10.0.9 through `PCB/tools/bin/kicad-cli`)

- The work used this command on every board: `kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones`, plus `sch erc --severity-all` and `sch export netlist`. Examples: [round 5 verification](../../PCB/reports/review/2026-12-21-round5-verification.md) and [servo layout](../../PCB/reports/review/2026-12-23-rev22-servo-layout.md).
- The wrapper unsets all host `KICAD*_SYMBOL_DIR`, `KICAD*_FOOTPRINT_DIR` and `KICAD*_3DMODEL_DIR` variables, so Flatpak uses its own tables. `pcb-env.sh` exports them for SKiDL ([kicad-cli](../../PCB/tools/bin/kicad-cli), [AGENTS.md](../../PCB/AGENTS.md)).
- `PCB/scripts/run_drc.sh` does **not** pass `--all-track-errors`, so it differs from the command in the reports. By default it writes into `PCB/reports/drc/` ([run_drc.sh](../../PCB/scripts/run_drc.sh)).
- Running DRC on a board copy outside its folder gives `lib_footprint_issues`. Running it in place gives `lib_footprint_mismatch` (9 per board). Run DRC in the board folder ([TA6586 routing](../../PCB/reports/review/2026-12-20-rev21-ta6586-routing.md)).
- `export_fab.sh` first exported Gerbers without `--check-zones`. The saved DRV8874 file had unfilled motor polygons and teardrops, so they would not have been plotted. Fixed in `e992525` ([round 5 verification](../../PCB/reports/review/2026-12-21-round5-verification.md)).
- Teardrops depend on the export method: `--check-zones` regenerates more of them than are stored ([Rev 2.2 TA6586 verification](../../PCB/reports/review/2026-12-22-rev22-verification-TA6586.md)). pcbnew Python does not expose the teardrop type, so scripts tagged it in the file text ([round 5 rework](../../PCB/reports/review/2026-12-21-round5-rework.md)).
- Footprints copied from one library share pad UUIDs. DRC then names the wrong part: it showed `R10.1` when the real fault was `R3.1` ([TA6586 routing](../../PCB/reports/review/2026-12-20-rev21-ta6586-routing.md), [one-side study](../../PCB/reports/review/2026-12-22-rev22-one-side-study.md)).
- `sch export netlist` always prints "schematic has annotation errors" for the inherited refs `TSOP`, `XT30U` and others. This warning is known and harmless ([rev21 schematic check](../../PCB/reports/review/rev21-schematic-check.md)).
- **[U]** The servo ERC `.rpt` files show 2 `footprint_link_issues` warnings. The servo verification reports "ERC 0". The counts differ by severity filter or timing ([rpt](../../PCB/reports/erc/rev22-servo-TA6586.rpt), [servo verification](../../PCB/reports/review/2026-12-23-rev22-servo-verification.md)).

### 2.3 Freerouting 2.0.1 (+ `PCB/tools/export_dsn.py`)

- It needs Java 21 (class file 65). Java 17 cannot start it. `pcb-env.sh` sets `FREEROUTING_JAVA` to `tools/jre21` ([environment.md](../../PCB/docs/environment.md), [two-layer study](../../PCB/reports/review/2026-12-20-two-layer-feasibility.md)).
- `-mp` (max passes) is ignored: DRV8874 ran 110 passes. `--router.optimizer.enabled=false` is rejected. Always wrap the run in `timeout 600` and give each attempt its own folder ([HANDOFF](../../PCB/HANDOFF.md), [two-layer study](../../PCB/reports/review/2026-12-20-two-layer-feasibility.md)).
- Inset the DSN boundary by 0.5 mm to meet the 0.7 mm copper-to-edge rule, because Freerouting keeps only 0.2 mm. One attempt lost the net classes (`a0`) ([two-layer study](../../PCB/reports/review/2026-12-20-two-layer-feasibility.md)).
- Rev 2.1 TA6586 took 6 attempts. `fr1` to `fr5` were thrown away: they cut the GND plane, used 0.6 mm vias and borrowed NC nets. Motor outputs and the INA237 block were done by the own router, because Freerouting "cannot make these shapes" ([TA6586 routing](../../PCB/reports/review/2026-12-20-rev21-ta6586-routing.md)).
- Rev 2.1 DRV8874: `fr1` and `fr2` ran 600 s without converging. After placement moves, `fr3` converged in about 4 min with 31 connections left, which were closed by script ([DRV8874 routing](../../PCB/reports/review/2026-12-20-rev21-drv8874-routing.md), [journal 12-21](../../journal/daily/2026-12-21.md)).
- Rev 2.2: Freerouting hung twice on TA6586. Its DRV8874 output was not used. A scripted rip-up router finished both boards ([TA layout](../../PCB/reports/review/2026-12-22-rev22-layout-TA6586.md), [DRV layout](../../PCB/reports/review/2026-12-22-rev22-layout-DRV8874.md)).
- In the 2-layer probe it finished but left 3 to 11 non-GND connections open per variant ([two-layer study](../../PCB/reports/review/2026-12-20-two-layer-feasibility.md)).
- `export_dsn.py` accepts only the two variants and writes into `.work/`. The studies used their own `mkdsn.py` instead. **[U]** It is unclear whether `export_dsn.py` was ever used after the handoff.

### 2.4 pcbparts.dev MCP (0.11.2, 17 tools, no key)

- What worked: `jlc_search`, `jlc_get_part`, `jlc_get_pinout`, `jlc_find_alternatives` and `datasheet_pdf` (the KEY drawing was fetched this way). It confirmed the stock of the buck candidates and found that INA238 had 1 pc at $24.71, which led to INA237 ([skill-test](../../PCB/reports/review/skill-test.md), [footprint resolution](../../PCB/reports/review/2026-12-20-rev21-footprint-resolution.md), [architecture lock](../../journal/decisions/2026-12-20-rev21-architecture-lock.md)).
- It was not available in every session. On 12-21 the LCSC picks used the LCSC and JLCPCB APIs directly ("pcbparts MCP was not connected"). Rev 2.2 also used direct APIs ([lcsc_picks](../../PCB/fab/assembly/lcsc_picks.md), [rev22 schematic](../../PCB/reports/review/2026-12-22-rev22-schematic.md)). `codex mcp list` does not show pcbparts unless the project is trusted ([environment.md](../../PCB/docs/environment.md)).
- The catalog pinout can contradict KiCad. For C2286, EasyEDA says pin 1 = A and KiCad `Device:LED` says pin 1 = K. This was never closed with a datasheet ([skill-test](../../PCB/reports/review/skill-test.md)).
- Stock snapshots do not tell you lead time. DRV8874PWPR had 0 stock everywhere (ETA 22.02.2027), so the drivers became hand-soldered parts. DRV8876 was proposed as a stand-in, with R18/R19 changed to 1.0k ([.remember 12-21](../../.remember/today-2026-12-21.done.md), [journal 12-22](../../journal/daily/2026-12-22.md)).

### 2.5 Vendored skills (26, pinned in `install_skills.sh`)

- All 26 `SKILL.md` files are present. Most skill scripts were run **only on the smoke board** ([skill-test](../../PCB/reports/review/skill-test.md)).
- Used on the real boards: `pcb-current-check` (copper drop and density in the routing, power/EMC and verification reports) and the `power-pcb-design` human gate, which stopped work for owner approval ([motor power qualification](../../PCB/reports/review/rev21-motor-power-qualification.md)). The `jlcpcb` skill was consulted and found **wrong or stale**. It gives 3 USD per Extended part and does not describe the Standard fee. Its rotation offsets match KiBot only for SOT-23, and it says +180 for SMB diodes without a source ([BOM consolidation](../../PCB/docs/design-decisions/rev22-bom-consolidation.md), [CPL audit](../../PCB/fab/assembly/CPL_rotation_audit.md)).
- Text only, never run: `new-circuit`, `design-review`, `erc-rules`, `jlcpcb`/`pcbway` ordering, `power-pcb-design` scripts. `digikey`, `mouser` and `element14` were never run because no keys were set ([skill-test](../../PCB/reports/review/skill-test.md)).
- Skill script gotchas ([skill-test](../../PCB/reports/review/skill-test.md)):
  - `gnd_graph.mjs` reports false GND splits on a board without zones.
  - `erc.mjs` and `drc.mjs` do not accept `--help`. One accidental call ran DRC on the backup project and wrote `PCB/build/`.
  - `gerber_check.py` needs scipy.
  - The py3.14 `PYTHONPATH` from `pcb-env.sh` breaks host scripts; run them with `env -u PYTHONPATH`.
  - `current_check` reports `vias: 1` on a board that has 0 vias.
  - `audit_release` fails when the BOM has no MPN column.
- `skidl-part-search LED` returned 5 RJ45 connectors.

### 2.6 Panel (`PCB/scripts/panelize.py`, KiKit 1.8.1)

The panel history shows how a fix that made DRC pass broke the panel:

1. 12-20: DRC reported `invalid_outline` (self-intersecting tab geometry) ([Elecrow decision](../../journal/decisions/2026-12-20-elecrow-fabrication.md)).
2. `8f7c379`: `panel_fix_outline.py` deleted the "duplicated" rail and board edges, and DRC `invalid_outline` went to 0.
3. 12-21 verification B1: no tabs and no mouse bites, and the board edges were fused to the rails ([verification](../../PCB/reports/review/2026-12-21-verification.md)). `e1a2e82` added tabs between the boards only.
4. The [final2 verification](../../PCB/reports/review/2026-12-21-final2-verification.md) marked the panel **PASS**, and the [Rev 2.2 export verification](../../PCB/reports/review/2026-12-22-rev22-export-verification.md) found "no blocker". Both missed the fused rails.
5. 12-22, [power switch verification](../../PCB/reports/review/2026-12-22-rev22-power-switch-verification.md) B1: the rails were fused along 74 mm. Fixed in `cc2ab95`: 4 mm gap, 48 mouse bites, panel 80.02 × 98.10 mm. The tagged `rev2.1-order` panel still has the bug ([panel fix](../../PCB/reports/review/2026-12-22-rev22-panel-fix-export.md)).

Lesson: DRC does not check panel separability. Check the plotted Edge.Cuts. A gap of 2 mm made the SW1 courtyard collide, so the gap is 4 mm.

Other panel issues:

- `panel/*.kicad_pro` and `.kicad_dru` are untracked (see git status), and their rules are looser than the boards: via 0.55 against 0.7, hole-to-hole 0.35 against 0.45 ([export verification](../../PCB/reports/review/2026-12-22-rev22-export-verification.md)).
- Panel zone fill differs from the single board in the TA6586 motor area. Equal-priority zones fill in net-name order, and the panel prefixes the net names **[U cause]** (same source).
- DRV refs are renumbered +100 for unique designators ([fabrication-rules](../../PCB/docs/fabrication-rules.md)).

### 2.7 BOM / CPL / JLCPCB browser quoting

- Rotation offsets come from KiBot, a third-party source. No official JLCPCB table was found. TSOT-23 had to change from +180 to **+270**; the preview confirmed it. The CP_Elec +180 offset **reversed** the polarity in the preview and was removed ([CPL audit](../../PCB/fab/assembly/CPL_rotation_audit.md), [journal 12-22](../../journal/daily/2026-12-22.md)).
- The TS-1187A has non-square pads (±3.0 × ±1.875 mm), so a part rotated 90° misses its pads. KEY rotation stays raw ([.remember 12-23](../../.remember/today-2026-12-23.md)).
- JLCPCB flagged two BOM lines with the same part (KEY C49234124) as "multiple lines matched". Merging them cleared the warning (`1ed3e0f`).
- Economic PCBA on 4 layers needs a **green** mask: it is greyed out with white mask and for "both sides". Live Rev 2.1 top-only: Economic 102.97 against Standard 121.61 USD ([journal 12-22](../../journal/daily/2026-12-22.md)).
- Rev 2.2 live quotes: A panel 109.07, B two boards 56.06 + 51.59, C TA6586 56.06 USD. Preview had no rotation errors. L1 had no 3D model. The first preview hung on "Processing files" until a page reload. Shipping for assembled boards is not visible before the cart ([quote Rev22](../../PCB/fab/quote/JLCPCB_quote_Rev22_2026-12-23.md)).
- `PCB/fab/check_assembly.py` passes: placed = top SMD − HAND − DNP, BOM designators = CPL designators. Panel 59 placed, 18 lines, 11 Basic / 7 Extended ([servo export](../../PCB/reports/review/2026-12-23-rev22-servo-export.md)).
- The browser agent worked from written briefs (`BROWSER_TASK*.md`) in read-only mode and stopped before the cart every time. It needed the user's JLCPCB login ([.remember 12-22](../../.remember/today-2026-12-22.done.md)).

### 2.8 Orchestration, roles and sub-agents

| Role (`.grok/agents`, `.codex/agents`, linked in `.claude/agents`) | Used on real boards? | Evidence |
| --- | --- | --- |
| verification | **Yes, heavily**: about 10 reports | [crosscheck](../../PCB/reports/review/2026-12-20-joltik-45-crosscheck.md), [final2](../../PCB/reports/review/2026-12-21-final2-verification.md), [servo verification](../../PCB/reports/review/2026-12-23-rev22-servo-verification.md) |
| pcb-layout | Yes | [round 5](../../PCB/reports/review/2026-12-21-round5-rework.md), [round 6](../../PCB/reports/review/2026-12-21-round6-ta6586.md), [Rev 2.2 TA](../../PCB/reports/review/2026-12-22-rev22-layout-TA6586.md), [.remember 12-20](../../.remember/today-2026-12-20.done.md) |
| power-electronics | Yes; it also covered EMC | [power-emc](../../PCB/reports/review/2026-12-21-power-emc.md), [round 5 power-emc](../../PCB/reports/review/2026-12-21-round5-power-emc.md) |
| manufacturing | Yes (fab README) | [fab/README](../../PCB/fab/README.md) |
| pcb-lead | Played by the main Claude session and, on 12-20, a Codex lead | [journal 12-21](../../journal/daily/2026-12-21.md), [journal 12-20](../../journal/daily/2026-12-20.md) |
| component-engineer | **[U]** It was queued for footprints, but no report names the role | [.remember 12-20](../../.remember/today-2026-12-20.done.md) |
| spice-engineer | Smoke board only | [skill-test](../../PCB/reports/review/skill-test.md) |
| si-emc, circuit-design, bringup | **No evidence of use.** Schematics were made by `gen_rev21/22_schematic.py`. The only bring-up plan is for the smoke board | [test-plan](../../PCB/docs/test-plan/led_3v3-bringup.md) |

Process gotchas:

- The Codex lead and its 4 workers hit the usage limit. The GPT-5.4 default was rejected by the account. Codex auto-review blocked 3 drafted reports, which were recovered by hand ([journal 12-20](../../journal/daily/2026-12-20.md)).
- Another agent committed to the wrong branch, and the commits were reverted ([.remember 12-22](../../.remember/today-2026-12-22.done.md)).
- A Grok or Codex session does not see the project MCP until it is restarted in a trusted folder ([environment.md](../../PCB/docs/environment.md)).
- `gen_rev21_schematic.py` must not be rerun: its baseline `.work/` folder is gone, and a rerun would drop the Rev 2.2 changes ([rev22 schematic](../../PCB/reports/review/2026-12-22-rev22-schematic.md)).

## 3. Open gaps and risks

1. **Reproducibility:** the routers, placement and teardrop scripts (`eng.py`, `pf.cpp`, `router.py`, `tie.py`, `stageT.py`, `place.py`) are in git-ignored `.work/`. The routing results cannot be regenerated from git.
2. KiCad MCP has not been exercised on a real-size board. Its value against `kicad-cli` plus pcbnew scripts is unmeasured.
3. No automated panel-separability check exists. Three verification passes missed the fused rails.
4. The panel project files are untracked and use looser rules. Panel copper fill differs from the single boards.
5. CPL offsets rely on third-party rules and visual preview checks. PCBWay and Elecrow CPLs are raw and unverified.
6. Several items are unchecked:
   - Roles never used on real boards: si-emc, circuit-design, bringup, spice.
   - Distributor skills, never run for lack of keys.
   - The `jlcpcb` skill content is wrong.
7. Definition of Done is not met: no bench data and no Rev 2.2 bring-up plan. The owner never released a production revision ([AGENTS.md](../../PCB/AGENTS.md), [journal 12-21](../../journal/daily/2026-12-21.md)).
8. Doc drift: the tool count is 260 in one doc and 261 in another, and the `rev2.1-order` panel bug is known but still in the tagged package.
