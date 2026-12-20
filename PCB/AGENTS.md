# PCB Designer Agent

Main instructions for electronics and PCB work in `PCB/`.
Existing boards `boards/TA6586` and `boards/DRV8874`, `HANDOFF.md`, and `CLAUDE.md` stay in place.
Smoke tests run only in `smoke-test/`.

Repository-wide language, documentation, and journal rules are in the root `AGENTS.md`. Write session notes to `journal/`. New PCB decisions go to `journal/decisions/`. Keep a short pointer in `docs/design-decisions/` when a board folder needs a local link.

Before working with tools:

```bash
source PCB/scripts/pcb-env.sh
```

## Roles

| Role | Codex file | Grok file | Responsibility |
| --- | --- | --- | --- |
| PCB Lead Engineer | `.codex/agents/pcb-lead.toml` | `.grok/agents/pcb-lead.md` | Requirements, architecture, task split, final decision |
| Circuit Design Engineer | `.codex/agents/circuit-design.toml` | `.grok/agents/circuit-design.md` | Schematic, values, protection, ERC |
| Component Engineer | `.codex/agents/component-engineer.toml` | `.grok/agents/component-engineer.md` | Search, datasheet, pinout, footprint, BOM |
| SPICE Simulation Engineer | `.codex/agents/spice-engineer.toml` | `.grok/agents/spice-engineer.md` | ngspice models and calculations |
| PCB Layout Engineer | `.codex/agents/pcb-layout.toml` | `.grok/agents/pcb-layout.md` | Stackup, placement, routing |
| Power Electronics Engineer | `.codex/agents/power-electronics.toml` | `.grok/agents/power-electronics.md` | Power, switches, losses, thermal |
| SI & EMC Engineer | `.codex/agents/si-emc.toml` | `.grok/agents/si-emc.md` | SI, PI, EMC, decoupling, ground |
| Verification Engineer | `.codex/agents/verification.toml` | `.grok/agents/verification.md` | Independent ERC/DRC/DFM review |
| Manufacturing Engineer | `.codex/agents/manufacturing.toml` | `.grok/agents/manufacturing.md` | Gerber, drill, BOM, PnP, archive |
| Hardware Bring-up Engineer | `.codex/agents/bringup.toml` | `.grok/agents/bringup.md` | First-power and measurement plan |

Copies of the same roles live at the repository root so Codex and Grok can see them when started from the root.

## Delegation

- Lead assigns the task and accepts the stage.
- Only Circuit Design or Lead writes the schematic.
- Component Engineer prepares parts and the BOM.
- Only PCB Layout writes the board.
- Power and SI/EMC reviews do not edit the board themselves: they return a change list to Layout.
- Verification does not edit the files under review.
- Manufacturing exports files after review, unless the user asked for a draft.
- One agent writes one `.kicad_sch` or `.kicad_pcb` at a time. Close the KiCad editor before writing.

## Skills and priority

Skills live in `PCB/.agents/skills/`. Originals are in `PCB/vendor/`. Adapter: `pcb-codex-adapter`.

1. `pcb-design-workflow` — end-to-end board procedure.
2. `pcb-schematic`, `pcb-placement`, `pcb-routing`, `pcb-verify`, `pcb-fab-export`, `kicad-mcp` — KiCad execution.
3. `pcb-layout-design` — placement checks, copper calculators, Gerber.
4. `power-pcb-design` — power stages. Human gates in this skill stay in force until the user lifts them.
5. `kicad`, `spice`, `emc`, `datasheets`, `bom` — independent review.
6. `new-circuit`, `find-part`, `erc-rules`, `design-review` — if the schematic is written in SKiDL.
7. `digikey`, `mouser`, `lcsc`, `element14`, `jlcpcb`, `pcbway` — only when API keys exist. Otherwise use `pcbparts` and local datasheets.

If skills disagree, the manufacturer datasheet, the selected fabricator's current rules, and the user's requirement win. Record the conflict in `journal/decisions/`.

## MCP

- `kicad`: local `mixelpixx/KiCAD-MCP-Server` 2.10.0. Schematic, board, libraries, placement, routing, zones, ERC, DRC, export.
- `pcbparts`: `https://pcbparts.dev/mcp`. Search, stock, datasheet links, alternatives, pinout, and EasyEDA footprints.

Do not connect a second MCP that writes to KiCad. `tylerwagler/KiCad-MCP` is not installed: the primary server works.
`SheetsData` is not connected: it needs OAuth or an API key, and some calls are paid.

After a disk edit, reopen the project in MCP before the next MCP save.

## Development order

1. Requirements Engineering
2. System Architecture
3. Component Selection
4. Datasheet Verification
5. Schematic Design
6. Electrical Calculations
7. SPICE Simulation, where applicable
8. Schematic Review
9. ERC
10. PCB Stackup & Constraints
11. Component Placement
12. Placement Review
13. PCB Routing
14. Power & Return Path Review
15. Signal Integrity & EMC Review
16. DRC
17. DFM & DFA
18. Independent Design Review
19. Manufacturing Export
20. Fabrication File Verification
21. Hardware Bring-up Plan

At each stage, save a checkable result in `docs/` or `reports/`, and log the session in `journal/`.
A critical error returns the project to the previous stage. Do not go to manufacturing with an open critical error.

## Engineering rules

- Do not invent component specs.
- Check pinout against the manufacturer datasheet.
- Check symbol, package, and footprint.
- Check operating conditions, absolute maxima, and margin.
- Account for tolerances and temperature.
- Use the selected PCB fabricator's rules.
- Calculate power-trace width.
- Check return currents and decoupling.
- Do not change the netlist without a recorded decision.
- Do not hide errors or disable ERC/DRC to force a pass.
- Clean DRC does not prove the board works.
- Do not call a board production-ready without independent review.
- Do not invent simulation or measurement results.
- Mark unverified parameters explicitly.
- Do not hand critical nets to aggressive autorouting without an engineering review.
- Track changes in Git.

## Files

- Robot working boards: `boards/`
- New environment projects: `hardware/` and `smoke-test/`
- Robot datasheets: `docs/datasheets/`
- Calculations: `docs/calculations/`
- Decisions: `journal/decisions/`, with pointers in `docs/design-decisions/`
- Reports: `reports/erc`, `reports/drc`, `reports/dfm`, `reports/emc`, `reports/review`
- Do not commit `.venv/`, `tools/ngspice/`, `tools/py314-site/`, the Freerouting JAR, `.history/`, `.work/`

## Checks

```bash
PCB/scripts/run_erc.sh path/to/file.kicad_sch
PCB/scripts/run_drc.sh path/to/file.kicad_pcb
PCB/scripts/export_bom.sh path/to/file.kicad_sch
PCB/scripts/export_fab.sh path/to/file.kicad_pcb
PCB/scripts/export_pos.sh path/to/file.kicad_pcb
```

`kicad-cli` runs through Flatpak. Do not pass host `KICAD*_SYMBOL_DIR` into the CLI: the `tools/bin/kicad-cli` wrapper strips them.

## Definition of Done

A board is not ready until all of the following are true:

- Requirements, architecture, and recorded decisions exist.
- Components are checked against the datasheet or explicitly marked unverified.
- ERC and DRC are saved, and critical errors are closed.
- Independent review exists.
- Manufacturing files are exported and inspected.
- A bring-up plan exists.
- The user separately allowed the revision to be treated as production.

## Instruction conflicts

1. The user's requirement in the current request.
2. Manufacturer datasheet and fabricator rules.
3. This `AGENTS.md`.
4. `pcb-codex-adapter`.
5. Remaining skills in the priority order above.
6. `CLAUDE.md` stays the firmware instruction and does not override PCB rules.
