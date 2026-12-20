# PCB skill check

Date: 2026-12-20. Board: `PCB/smoke-test/led-3v3/`. Working boards `boards/TA6586` and `boards/DRV8874` were not changed.

This is an environment check. Clean ERC/DRC does not make the board production-ready. The C2286 manufacturer datasheet was not read.

## Summary

| Group | Result |
| --- | --- |
| Skills in place | 26 of 26 `SKILL.md` |
| Smoke board | ERC 0, DRC 0, unrouted 0, parity 0 |
| Skill scripts | Most were run on the smoke board |
| MCP | `kicad` and `pcbparts` answered |
| Subagents | `verification` and `spice-engineer` finished successfully |
| Not run | DigiKey, Mouser, element14: keys not set. Freerouting, GUI smoke, power-pcb-design |

## Smoke board

`make smoke` rebuilt `led-3v3`. Saved reports:

- ERC `reports/erc/led_3v3.erc.json`, 2026-12-20T04:51:31: 0 violations
- DRC `reports/drc/led_3v3.drc.json`, 2026-12-20T04:51:35: 0 violations, 0 unrouted, 0 parity
- Workflow repeat: `erc.mjs` — `ERC: 0 errors, 0 warnings`; `drc.mjs --parity` — `DRC: 0 errors, 0 warnings, 0 unrouted, 0 parity issues`
- MCP repeat at 05:00: ERC 0; DRC 0 violations, 0 unconnected pads. Zones were not refilled. The project was closed without saving. Board file times did not change: schematic 04:51:17, board 04:51:27

Board analyzer contents: 4 packages, 11 segments, 0 vias, 0 zones, outline 30.0 x 20.0 mm, `routing_complete` true. MCP `get_board_info` showed 30.1 x 20.1 mm.

Nets: `/+3V3` J1.1 C1.1 R1.1; `/GND` J1.2 C1.2 D1.1; `/LED_A` R1.2 D1.2.

## Skills

| Skill | What was done | Result |
| --- | --- | --- |
| `pcb-codex-adapter` | Read | Local paths and skill priority recorded |
| `pcb-design-workflow` | `erc.mjs`, `drc.mjs --parity`, `gnd_graph.mjs`, `net_pads` | ERC/DRC 0. `gnd_graph` is unreliable on a board without zones, see below |
| `pcb-verify` | Same ERC/DRC/parity gates | 0 / 0 / 0 / 0 |
| `pcb-schematic` | Smoke schematic already built through MCP | ERC 0. Separate `verify_netlist.mjs` was not run |
| `pcb-placement` | Smoke placement already on the board | Separate `place.py` was not run |
| `pcb-routing` | Smoke routes already exist | Freerouting was not run |
| `pcb-fab-export` | `export_fab.py` into `fab-skill/` | DRC 0, BOM 4 lines, Gerber, drill, pos, zip. Warning: place origin 0,0 |
| `kicad-mcp` | Live MCP calls | Opened smoke through SWIG, ERC, DRC, footprint search, `Device:LED` pins |
| `kicad` | `analyze_schematic`, `analyze_pcb`, `cross_analysis`, `analyze_gerbers` | Schematic: 7 findings, 1 error SS-001, 1 warning RS-001. Board: 4 findings, 0 error, 1 warning TE-001. Cross: no findings. Gerber: warning GR-003 |
| `spice` | `simulate_subcircuits.py` and separate ngspice | 1 pass: C1, Z=1.618 ohm at 1 MHz, generic ESR model. 10k/10k divider: V(out)=1.65 V |
| `emc` | `analyze_emc.py` | 5 findings, score 86.5. This is screening, not a compliance result |
| `bom` | `bom_manager.py analyze` | 4 parts, none have MPN |
| `lcsc` | `search_lcsc.py C2286` | 1 hit, basic, stock 9586179, price 0.0077 |
| `find-part` | `pcbparts` `jlc_search`, `jlc_get_part`, `jlc_get_pinout`; fallback `skidl-part-search` | C2286 found. Local `LED` search returned 5 RJ45 connectors, not `Device:LED` |
| `datasheets` | `_smoke_v14_roundtrip.py` | PASS. C2286 PDF was not downloaded or extracted |
| `pcb-layout-design` | `placement_from_kicad`, `placement_check`, `pcbcalc`, `audit_release` | Placement: ERROR 0, WARN 1. `gerber_check.py` did not start: scipy missing |
| `pcb-current-check` | `net_pads.py`, `current_check.py` | Calculation assuming 4 mA, not a measurement |
| `new-circuit` | Skill text only | No new SKiDL schematic was created |
| `design-review` | Skill text only | SKiDL review was not run: the smoke schematic is not SKiDL |
| `erc-rules` | Skill text only | SKiDL `ERC()` was not run |
| `jlcpcb` | Skill text only | No order was placed |
| `pcbway` | Skill text only | No order was placed |
| `power-pcb-design` | Skill text only | Smoke has no power stage. Human gates were not lifted |
| `digikey` | Key not set | Live search was not run |
| `mouser` | Key not set | Live search was not run |
| `element14` | Key not set | Live search was not run |

## Run numbers

Schematic, `kicad`:

- SS-001 error: MPN 0 of 4
- RS-001 warning: `+3V3` has no PWR_FLAG
- info: decoupling, LED with resistor, lifecycle not run, DS-003

Board, `kicad`:

- TE-001 warning: test points 0 of 3 nets
- info: no fiducials, `/+3V3` and `/GND` width 0.4 mm

EMC:

- GP-002 error: no ground pour
- VS-001 warning: no stitching via
- GP-001, IO-001, EE-001 info
- `emc_risk_score` 86.5, standard `fcc-class-b`

SPICE:

- `spice.json`: decoupling C1, status pass, `z_at_1MHz_ohms` 1.6183, `model_note` generic ESR
- Independent ngspice-42: V(in)=3.3 V, V(out)=1.65 V, current 165 uA
- LED Vf and real C1 ESR were not modeled

`pcbcalc`, calculated:

- 0.004 A, 17.2 mm, 0.4 mm, 1 oz: drop 0.090 mV
- 330 ohm and 0.1 uF: tau 33 us, fc 4822.88 Hz

`current_check`, calculated, 4 mA assumption:

- JSON: `/+3V3` drop 0.04 mV, `/GND` 0.07 mV, max 0.01 A/mm
- Table rounded 0.004 A current to 0.0
- Images `build/current_P3V3.png` and `build/current_GND.png`: traces visible, density low
- JSON lists `vias: 1` for both cases, while the board file has 0 vias. This is a tool mismatch, not a board edit

Placement:

- `placement_from_kicad`: 4 parts, 30.0 x 20.0 mm
- `placement_check`: ERROR 0, WARN 1, J1 `(6.0, -9.275)` is off the 0.25 mm grid
- No PNG: matplotlib is not installed

Gerber and audit:

- `analyze_gerbers.py` on `fab/gerber`: GR-003, no drill in this folder. Drill is in `fab/drill/led_3v3.drl`
- `fab-skill` contains PTH and NPTH
- Repeat `audit_release.py fab --layers 2`: errors 1, warnings 2, exit 1. Error: `fab/led_3v3.bom.csv` has no MPN column. Warnings: aperture on `B_Courtyard` and `B_Fab`
- Same audit with `--pcb-only`: errors 0, warnings 2, exit 1
- `audit_release.py fab-skill --layers 2`: errors 0, warnings 0, exit 0
- Saved log `audit-release.stdout` matches the `--pcb-only` run, not the BOM audit

## Part search

`pcbparts`, live call:

- `jlc_search` `LED red 0603`: C2286, KT-0603R, basic, snapshot stock 9526255, price 0.0076, data at 2026-12-19T12:03:16Z
- `jlc_get_part` C2286 live: stock 9508423, price 0.0076, reply with `observed_at` 2026-12-20T01:51:05Z
- EasyEDA pinout C2286: pin 1 = A, pin 2 = K
- KiCad `Device:LED`: pin 1 = K, pin 2 = A
- Footprint `LED_SMD:LED_0603_1608Metric` found

Catalog polarity and KiCad footprint polarity disagree. The manufacturer datasheet was not read, so the mismatch is not closed.

`skidl-part-search LED` after library indexing finished with code 0 and returned 5 RJ45 connectors. Footprints were unavailable: the current folder had no `fp-lib-table`.

## Subagents

`verification` read saved ERC/DRC, schematic, and board, and edited nothing. It confirmed 0 / 0 / 0 / 0 and separately wrote that the board is not production-ready: no C2286 datasheet, no MPN, polarity not checked.

`spice-engineer` reran the divider and got V(out)=1.65 V. C1 numbers were taken from `spice.json`. LED Vf and C1 ESR were not simulated.

## Limits

- `pcb-env.sh` injects numpy for Python 3.14. kicad-happy and layout scripts were run through `env -u PYTHONPATH /usr/bin/python3`.
- `gerber_check.py` needs scipy. System Python and KiCad Python have no scipy.
- `gnd_graph.mjs` wrote: 7 GND items, 2 copper pieces, stray C1.2. The board has no zones. DRC, `net_pads`, and `pcbnew` parsing show GND is connected and nothing is unrouted. The `gnd_graph` result without zone fill was not used as a verdict.
- `erc.mjs` and `drc.mjs` do not accept `--help`. An accidental `drc.mjs --help` from `PCB/` ran DRC on backup project `BackupProjects_danilae007_personal_0_20261219` and wrote `PCB/build/drc.json`. Backup board time stayed 2026-12-19 04:17:46. Directory `PCB/build` was deleted. Working boards were not changed.
- KiCad GUI was open on a board other than smoke. MCP opened smoke through SWIG.
- GUI open of smoke, GerbView, and 3D were not done.
- DigiKey, Mouser, and element14 keys are not set.

## Files

- Logs: `reports/review/skill-test-logs/`
- Live checks for this report: `reports/review/skill-test-logs/live-checks.txt`
- Analysis: `smoke-test/led-3v3/analysis/`
- Skill export: `smoke-test/led-3v3/fab-skill/`
- MCP DRC: `smoke-test/led-3v3/build/mcp-drc-skill-test.txt`

Working boards after the check:

- `boards/TA6586/MiniSumo_TA6586.kicad_pcb` — 2026-12-20 03:31:18
- `boards/DRV8874/MiniSumo_DRV8874.kicad_pcb` — 2026-12-20 03:31:23
