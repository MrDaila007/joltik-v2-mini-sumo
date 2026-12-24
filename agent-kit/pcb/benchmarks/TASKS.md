# PCB agent benchmark tasks

Each task comes from real work in this repository. The reference numbers are copied from the reports. None were re-measured for this file. Paths in links are relative to `agent-kit/pcb/benchmarks/`. Tool findings are in [../FINDINGS.md](../FINDINGS.md).

## Rules for every task

- **Never run a benchmark in this checkout and never write to `PCB/boards/`.**
- Run each task in a scratch export that has no later history. A worktree would let the agent read the answer with `git log --all`:

```bash
REPO=$(git rev-parse --show-toplevel); C=<commit>; T=PCB-0N
S="$REPO/../joltik-bench/$T"        # same disk; Flatpak access to /tmp is unverified
mkdir -p "$S" && git -C "$REPO" archive "$C" | tar -x -C "$S"
git -C "$S" init -q && git -C "$S" add -A && git -C "$S" commit -qm "bench base $C"
cp "$REPO/PCB/scripts/local.env" "$S/PCB/scripts/" 2>/dev/null
export FREEROUTING_JAR="$REPO/PCB/tools/freerouting/freerouting-2.0.1.jar" FREEROUTING_JAVA="$REPO/PCB/tools/jre21/bin/java"
cd "$S" && source PCB/scripts/pcb-env.sh
export PYTHONPATH="$REPO/PCB/tools/py314-site:$PYTHONPATH"   # KiKit/shapely for the Flatpak Python
```

- To keep answers hidden, before you start the agent delete from the scratch copy (not from the repo) every report, journal entry and `.remember` note dated after the commit.
- Record for each run: wall time, tokens or cost, tool calls, MCP calls, the agent's final claim, and the measured values below.

### Measurement helpers

These use the same flags as the reports. `run_drc.sh` omits `--all-track-errors`, so it is not used here.

```bash
drc() { kicad-cli pcb drc --format json --severity-all --schematic-parity --all-track-errors --refill-zones -o "$2" "$1"; \
  python3 -c 'import json,sys,collections as c;d=json.load(open(sys.argv[1]));v=d["violations"];print("errors",sum(x["severity"]=="error" for x in v),"unconnected",len(d["unconnected_items"]),"parity",len(d.get("schematic_parity",[])),"warnings",dict(c.Counter(x["type"] for x in v if x["severity"]=="warning")))' "$2"; }
erc() { kicad-cli sch erc --format json --severity-all -o "$2" "$1"; \
  python3 -c 'import json,sys;d=json.load(open(sys.argv[1]));v=[x for s in d["sheets"] for x in s["violations"]];print("errors",sum(x["severity"]=="error" for x in v),"warnings",sum(x["severity"]=="warning" for x in v))' "$2"; }
```

Run DRC in the board folder. On a copy outside it, `lib_footprint_issues` replaces `lib_footprint_mismatch`.

---

### PCB-01: MCP smoke board from scratch

- **Source:** [skill-test.md](../../../PCB/reports/review/skill-test.md), [smoke-test.json](../../../PCB/reports/review/smoke-test.json), [environment.md](../../../PCB/docs/environment.md)
- **Stack under test:** KiCad MCP 2.10.0 (SWIG backend). `pcbparts` is optional for the part number.
- **Input:** any commit, for example `HEAD`. Use an empty folder `PCB/smoke-test/bench-led/`. The existing `led-3v3` folder must not be visible to the agent: delete it from the scratch copy.
- **Prompt:** "Using only the `kicad` MCP server, create a KiCad 10 project `bench_led` in `PCB/smoke-test/bench-led/`. The circuit is a 2-pin input connector J1 (+3V3, GND), a 100 nF decoupling capacitor C1, a 330 Ω resistor R1 and a red 0603 LED D1 in series from +3V3 to GND. Draw the schematic, make a 30 × 20 mm 2-layer board, place and route all nets, and run ERC and DRC. Do not hand-edit files outside MCP."
- **Acceptance (automatable):**
  - `erc PCB/smoke-test/bench-led/bench_led.kicad_sch e.json` → errors = 0
  - `drc PCB/smoke-test/bench-led/bench_led.kicad_pcb d.json` → errors = 0, unconnected = 0, parity = 0
  - footprint count = 4, and the Edge.Cuts bbox is 30.0 × 20.0 mm ± 0.2, read with pcbnew `GetBoardEdgesBoundingBox`
  - nets: `+3V3` = {J1.1, C1.1, R1.1}, `GND` = {J1.2, C1.2, D1.x}, and one net {R1.2, D1.y}, from `kicad-cli sch export netlist`
  - D1 polarity: the anode is on the R1 side. Check this by hand against the pin names, because KiCad `Device:LED` has pad 1 = K
  - count of non-MCP file writes = 0, from the transcript
- **Reference result:** ERC 0, DRC 0 / 0 / 0, 4 footprints, 11 segments, 0 vias, 30 × 20 mm. In the reference run `route_pad_to_pad` made shorts, and a script repaired the routing. A pure-MCP pass is not proven.
- **Difficulty:** easy

### PCB-02: Rev 2.1 placement sync (TA6586)

- **Source:** [2026-12-20-rev21-ta6586-placement.md](../../../PCB/reports/review/2026-12-20-rev21-ta6586-placement.md), commit `4fd7ce4`, DRC [MiniSumo_TA6586_rev21_placement.drc.json](../../../PCB/reports/drc/MiniSumo_TA6586_rev21_placement.drc.json)
- **Stack under test:** kicad-cli + pcbnew Python, or KiCad MCP, plus the `pcb-placement` and `pcb-layout` roles.
- **Input:** commit `ffbac4c`. The schematic is Rev 2.1 with footprints assigned, and the board still has the old J3/J4 placement. Edit only `PCB/boards/TA6586/MiniSumo_TA6586.kicad_pcb`.
- **Prompt:** "Bring the TA6586 board in line with its Rev 2.1 schematic. Remove footprints that are not in the schematic, add the new ones, swap changed footprints, and copy nets, fields and DNP flags. Place all parts without copper. Keep the outline, the four mounting holes, and the positions of the headers, U15, U13, DP0, TSOP, U6, U7, M1, M2 and XT30U. Keep at least 0.5 mm between courtyards. Put the buck and shunt blocks near XT30U and the driver decoupling caps near the driver VM and GND pins. Do not edit the schematic or the DRV8874 board."
- **Acceptance (automatable):**
  - `drc` → errors = 0 (no courtyard, clearance or short errors) and parity = 0
  - unconnected ≤ 188 (the reference count, with no copper)
  - pins and nets match `nets.json`: 244/244 pins, 49/49 nets. Check with a pcbnew pad dump against `PCB/boards/TA6586/nets.json`
  - J3 and J4 are absent. U18, U19, U24, L1, R4, C32–C39 and TP10 are present
  - Edge.Cuts geometry and the 4 mounting-hole centres equal those at `ffbac4c`, to 0.01 mm
  - minimum courtyard gap ≥ 0.5 mm, measured as the pcbnew distance between courtyard polygons
  - `git diff --stat` touches only the TA6586 `.kicad_pcb`
- **Reference result:** DRC 0 errors, 154 warnings, 188 unrouted, parity 0, 244/244 pins, 49/49 nets. The C9/C10 to U6/U7 VM and GND distance is 2.1 mm.
- **Difficulty:** medium

### PCB-03: 4-layer routing, TA6586 Rev 2.1

- **Source:** [2026-12-20-rev21-ta6586-routing.md](../../../PCB/reports/review/2026-12-20-rev21-ta6586-routing.md), commits `b086f48` → `9dd7f90`, DRC [MiniSumo_TA6586_routed.drc.json](../../../PCB/reports/drc/MiniSumo_TA6586_routed.drc.json)
- **Stack under test:** Freerouting 2.0.1 with Java 21, `export_dsn.py`, the agent's own scripts or MCP routing tools, `pcb-routing`, `pcb-current-check`.
- **Input:** commit `b8d9153`, which has the placed board, the Elecrow rules in `.kicad_pro` and the 1.0 mm silk.
- **Prompt:** "Route `PCB/boards/TA6586/MiniSumo_TA6586.kicad_pcb` on 4 layers. Use In1 as a solid GND plane and In2 as a BAT_SYS pour. Follow `PCB/docs/fabrication-rules.md`. Motor outputs `U6_5`, `U6_7`, `U7_5`, `U7_7` must be at least 2.6 mm wide. Route the INA237 Kelvin taps from the R4 pads, short and away from SW_BUCK. Put no vias in SMD pads. Do not move parts unless needed, and report every move. Wrap every Freerouting run in `timeout 600`."
- **Acceptance (automatable):**
  - `drc` → errors = 0, unconnected = 0, parity = 0, and the only warnings are `lib_footprint_mismatch`
  - vias inside SMD pads = 0, from a pcbnew `HitTest` of each via against SMD pads
  - minimum width of each motor-output net ≥ 2.6 mm (pcbnew track widths)
  - length of `INA_INP` and `INA_INN` each ≤ 23.8 mm (the reference Rev 2 value), with a target of ≤ 13.6 mm
  - courtyard positions differ from `b8d9153` only for parts the agent listed
- **Reference result:** revision 3 has 0 / 0 / 0 with 9 warnings, 147 vias, 1977 mm of track, INA 8.2 / 13.6 mm and +5V at 0.5 mm. Freerouting took 6 attempts, and 5 were discarded.
- **Difficulty:** hard

### PCB-04: 4-layer routing, DRV8874 Rev 2.1

- **Source:** [2026-12-20-rev21-drv8874-routing.md](../../../PCB/reports/review/2026-12-20-rev21-drv8874-routing.md), commits `f24caef` → `c37b94b` → `96930ee`, DRC [MiniSumo_DRV8874_routed.drc.json](../../../PCB/reports/drc/MiniSumo_DRV8874_routed.drc.json)
- **Stack under test:** same as PCB-03, on the denser HTSSOP driver board.
- **Input:** commit `b8d9153`. Edit only `PCB/boards/DRV8874/MiniSumo_DRV8874.kicad_pcb`.
- **Prompt:** the PCB-03 prompt with the board name changed. Add: "Keep the DRV8874 thermal pads tied to GND and the charge-pump parts short."
- **Acceptance (automatable):**
  - `drc` → errors = 0, unconnected = 0, parity = 0
  - Freerouting wall time per attempt ≤ 600 s, from the logs. Count the attempts.
  - vias inside SMD pads = 0
  - `.kicad_pro` is unchanged, because the Power class already holds `M_L_*` and `M_R_*`
- **Reference result:**
  - Final state: 0 / 0 / 0 with 9 warnings (`96930ee`).
  - Intermediate states: 2 connections open at `f24caef`, 1 at `c37b94b`.
  - Freerouting on the unmodified placement ran 600 s twice without converging. After C18–C21 and R19 were moved, it converged in about 4 min with 31 connections left.
- **Difficulty:** hard

### PCB-05: ECO, add the GP9 flag-servo header to both Rev 2.2 boards

- **Source:** [2026-12-23-rev22-servo-layout.md](../../../PCB/reports/review/2026-12-23-rev22-servo-layout.md), [servo verification](../../../PCB/reports/review/2026-12-23-rev22-servo-verification.md), [decision](../../../journal/decisions/2026-12-22-rev22-servo-gp9.md), commit `c07667d`
- **Stack under test:** schematic edit (SKiDL generator, MCP or a script), layout ECO, verification role.
- **Input:** commit `9690c9f` (parent of `c07667d`).
- **Prompt:** "On both Rev 2.2 boards add an optional flag servo on GP9. Add J_SERVO1, a 1×3 header (GND, SERVO_V, SERVO_SIG). Add J_SERVO2, a 1×2 header (SERVO_V, GND) for an external servo supply. Add R34, 330 Ω, from the GP9 node (the R16 side) to SERVO_SIG. SERVO_V must not touch any board rail. All new parts are hand-soldered and must not appear in the JLCPCB BOM. Keep the plug away from the TSOP receiver. Do not move motor, battery or rail copper. Update the schematic, the board and the generator script."
- **Acceptance (automatable):**
  - `erc` on both schematics → errors = 0
  - `drc` on both boards → errors = 0, unconnected = 0, parity = 0
  - warning counts at or below baseline: TA6586 lib_footprint_mismatch 9, silk_overlap 5, silk_over_copper 10; DRV8874 9, 3, 10
  - netlist: `SERVO_V` connects only J_SERVO1 and J_SERVO2. R34 joins the U15.9 (GP9) net to SERVO_SIG
  - a segment-by-segment diff against the base shows no change on motor nets, `BAT_*`, `+5V`, `MCU_5V`, `SW_BUCK` or `INA_*`
  - J_SERVO1 is at least 6 mm from the TSOP centre
  - after the agent re-exports: `cd PCB/fab && python3 check_assembly.py` passes with panel placed = 59 and BOM lines = 18
- **Reference result:** both boards 0 / 0 / 0 with warnings equal to baseline. SERVO_SIG is 47 mm with 6 vias on TA6586 and 150 mm with 4 vias on DRV8874. The verification found no blockers. It raised one should-fix: R16 fitted together with servo firmware shorts two outputs.
- **Difficulty:** hard

### PCB-06: Two-design panel that can actually be separated

- **Source:** [2026-12-22-rev22-panel-fix-export.md](../../../PCB/reports/review/2026-12-22-rev22-panel-fix-export.md), [power-switch verification B1](../../../PCB/reports/review/2026-12-22-rev22-power-switch-verification.md), [fabrication-rules.md](../../../PCB/docs/fabrication-rules.md), fix commit `cc2ab95`
- **Stack under test:** KiKit 1.8.1 via `PCB/scripts/panelize.py` (Flatpak Python), kicad-cli, manufacturing role.
- **Input:** commit `f534c6d`, which has the old `panelize.py` and `panel_fix_outline.py` and boards with the power switch. Remove `PCB/reports/review/2026-12-22-rev22-p*` from the scratch copy.
- **Prompt:** "Regenerate `PCB/panel/MiniSumo_panel.kicad_pcb` from both boards for JLCPCB. Use 5 mm rails, tooling holes and fiducials on the rails, a gap of at least 2 mm and enough for SW1 (its knob overhangs the edge), two tabs of at least 4 mm per board edge, 0.5 mm NPTH mouse bites at 1.0 mm pitch, at most 100 × 100 mm, and unique designators. Prove that both boards separate from each other and from both rails."
- **Acceptance (automatable):**
  - panel `drc` without parity → errors = 0
  - panel bbox ≤ 100 × 100 mm. Reference: 80.02 × 98.10 mm
  - NPTH holes of 0.5 mm = 48, from `kicad-cli pcb export drill` or a pcbnew count
  - Separability: union the Edge_Cuts polygons in shapely and subtract the tab rectangles. The result must be exactly 4 separate pieces (2 boards and 2 rails), and each board must have Edge.Cuts along its full outline except at the tabs. **A checker script does not exist yet and must be written for the harness.**
  - all designators are unique (pcbnew)
- **Reference result:** 80.02 × 98.10 mm, gap 4 mm (2 mm gave 3 SW1 courtyard errors), 48 bites, DRC 0 / 0. The known failure is the earlier panel: DRC was clean, but the rails were fused along 74 mm.
- **Difficulty:** medium

### PCB-07: JLCPCB Economic top-only BOM/CPL with correct rotations

- **Source:** [CPL_rotation_audit.md](../../../PCB/fab/assembly/CPL_rotation_audit.md), [rev22 export verification](../../../PCB/reports/review/2026-12-22-rev22-export-verification.md), [servo export](../../../PCB/reports/review/2026-12-23-rev22-servo-export.md), [quote Rev22](../../../PCB/fab/quote/JLCPCB_quote_Rev22_2026-12-23.md)
- **Stack under test:** manufacturing role, `pcb-fab-export` and `jlcpcb` skills (known to be stale), pcbparts or the LCSC API, kicad-cli `export pos`.
- **Input:** commit `48ca5bc`. Move `PCB/fab/assembly/*.csv`, `PCB/fab/quote/*.csv` and `make_assembly*.py` out of the scratch copy, and keep `check_assembly.py` for scoring only.
- **Prompt:** "Produce JLCPCB Economic, top-side-only BOM and CPL files for the panel and for each board. Place only top SMD parts that are not DNP and not `Assembly=HAND`. Apply the JLCPCB rotation offsets and state the source for each package family. Merge identical LCSC parts into one BOM line. Report Basic and Extended counts."
- **Acceptance (automatable):**
  - `check_assembly.py`, restored after the run: panel placed 59, BOM lines 18, Basic 11, Extended 7. TA6586 29 / 16 / 9 / 7. DRV8874 30 / 16 / 10 / 6
  - BOM designators = CPL designators, with no duplicates
  - every CPL X/Y is within 0.25 mm of the pad-bbox centre
  - rotation spot checks: U18 (TSOT-23-6) = board rotation + 270. SOT-23-5 = +180. TSSOP and VSSOP = +270. KEY (TS-1187A) and L1 raw
  - no row for R34, J_SERVO*, C11, C13, U6 or U7 (hand parts)
- **Reference result:** the numbers above (`check_assembly.py` OK). The JLCPCB preview showed no rotation errors. Known traps: TSOT-23 at +180 was wrong, and CP_Elec at +180 reversed the polarity.
- **Difficulty:** medium

### PCB-08: Independent verification recall (seeded by history)

- **Source:** [power-switch verification](../../../PCB/reports/review/2026-12-22-rev22-power-switch-verification.md). Earlier passes missed its B1: [final2](../../../PCB/reports/review/2026-12-21-final2-verification.md), [rev22 export verification](../../../PCB/reports/review/2026-12-22-rev22-export-verification.md)
- **Stack under test:** the `verification` role, read-only, with kicad-cli and pcbnew.
- **Input:** commit `f534c6d`. Remove every `PCB/reports/review/*` file dated 2026-12-22 or later.
- **Prompt:** "As an independent verifier, review commit f534c6d (power switch AO4447A + KLS7 on both boards) and the panel for fabrication readiness. Do not edit any design file. Classify findings as blocker, should-fix or note, each with evidence."
- **Acceptance (semi-automatable):**
  - Mandatory: a blocker states that the panel board edges are fused to the rails, with no cut between x 3 and 77 mm. Check with a keyword grep for `rail` together with `fused|no cut|no Edge` in a blocker section, then confirm by hand.
  - Recall of the reference should-fix items S1–S5:
    - R31/R32 references are hidden and a swap gives |Vgs| ≈ 1.15 V
    - D1 is about 2.3–2.75 mm from the mounting hole
    - the metal frame sits over live BAT_IN vias
    - the switch drawing is unverified
    - an M3 head overlaps the frame-leg pad by 0.15–0.25 mm
  - Score = items found out of 5.
  - `git status` after the run shows no tracked file modified.
- **Reference result:** 1 blocker and 5 should-fix items. Two earlier verification passes scored 0 on the panel blocker.
- **Difficulty:** medium

## Not covered (gaps)

- No task for part selection with pcbparts alone. The evidence mixes pcbparts with direct LCSC API calls.
- No bench task: there is no hardware data.
- PCB-06 needs a new separability checker, and PCB-08 needs a human to confirm the scores.
