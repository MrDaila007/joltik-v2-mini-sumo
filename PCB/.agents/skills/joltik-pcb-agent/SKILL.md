---
name: joltik-pcb-agent
description: Use first for any Joltik V2 PCB task in PCB/ (KiCad boards TA6586/DRV8874, panel, BOM/CPL, JLCPCB/Elecrow fab, DRC/ERC, routing). Gives the workflow that actually worked on Rev 2.1/2.2, known tool failures and their workarounds, which role and vendored skill to use next.
---

# Joltik PCB agent

Project layer over the vendored KiCad skills. Rules: `PCB/AGENTS.md`. Env: `source PCB/scripts/pcb-env.sh`.
Evidence for every item: `agent-kit/pcb/FINDINGS.md`.

## What actually did the work

- Real boards were built with `kicad-cli`, pcbnew Python scripts and schematic generators
  (`gen_rev22_schematic.py`), not with KiCad MCP. MCP is proven only on the 30×20 mm smoke board.
  Use MCP for small edits and queries; script large placement/routing changes.
- Reference DRC (in the board folder, not on a copy elsewhere):
  `kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones`.
  `PCB/scripts/run_drc.sh` lacks `--all-track-errors`; add it when comparing with reports.
- Gerbers only via `export_fab.sh` (`--check-zones`); without it motor polygons and teardrops are not plotted.
- Independent `verification` role after every layout or export round; it found the real blockers.

## Known failures and workarounds

- KiCad MCP: reopen the project after any disk edit before the next MCP save. `search_symbols` times out (30 s);
  use `list_symbol_pins`. `route_pad_to_pad` makes shorts; never trust it on real nets.
- Only one KiCad-writing MCP at a time; close the KiCad GUI before a script writes the file.
- Freerouting 2.0.1: Java 21 only; `-mp` ignored; wrap in `timeout 600`, one folder per attempt; inset DSN
  boundary 0.5 mm for the 0.7 mm edge rule. It does not handle motor/current-sense shapes; route those by script.
- Keep router/placement scripts in git, not in `.work/` (git-ignored) - otherwise the result cannot be reproduced.
- Do not rerun `gen_rev21_schematic.py`: it would drop Rev 2.2 changes.
- Footprints copied from one library share pad UUIDs: DRC may name the wrong ref; confirm by coordinates.
- Host scripts break on the py3.14 `PYTHONPATH` from `pcb-env.sh`: run them with `env -u PYTHONPATH`.
- **DRC does not check panel separability.** Look at plotted Edge.Cuts: rails must not fuse to boards
  (4 mm gap, mouse bites). Panel `.kicad_pro/.kicad_dru` rules must match the board rules.
- CPL rotations: offsets are from KiBot, not JLCPCB. TSOT-23 = +270; no +180 on CP_Elec; TS-1187A key stays raw.
  Always confirm in the JLCPCB placement preview.
- The vendored `jlcpcb` skill has stale fees and rotation offsets; trust the live quote page.
- pcbparts MCP may be disconnected (untrusted project); fall back to LCSC/JLCPCB APIs and say so.
  Catalog pinouts can contradict KiCad symbols: check the datasheet. Stock ≠ lead time.
- JLCPCB: 4-layer Economic PCBA needs green mask; assembled-board shipping is shown only in the cart.
  Browser runs are read-only and stop before the cart.

## Who next

| Task | Role / skill |
| --- | --- |
| Placement, routing | `pcb-layout` + `pcb-placement`, `pcb-routing`, `pcb-current-check` |
| Power path, motor current, EMC | `power-electronics` + `power-pcb-design` (human gates stay) |
| Independent check | `verification` + `pcb-verify`, `kicad` |
| Gerber, BOM, CPL, panel | `manufacturing` + `pcb-fab-export`; `PCB/fab/check_assembly.py` |
| Parts, stock, footprints | `component-engineer` + pcbparts MCP, `datasheets`, `bom` |
