# Rev 2.1 DRV8874 placement (JOLTIK-44 step 4)

20 December 2026. Scope: placement of `PCB/boards/DRV8874/MiniSumo_DRV8874.kicad_pcb` only. No copper, no zones, no schematic or netlist edit. `boards/TA6586` was not touched. Pre-edit backup: `PCB/.work/drv8874/MiniSumo_DRV8874.pre-step4.kicad_pcb` (git-ignored). Helper scripts (`sync1.py`, `sync2b.py`, `place.py`, `gaps.py`, `metrics.py`, `par.sh`, `py.sh`) are in the same git-ignored folder; they are the TA6586 scripts with `D1` added to the BOM-exclude list. Method as in [the TA6586 step](2026-12-20-rev21-ta6586-placement.md): pcbnew (Flatpak python) with no KiCad editor open. The MCP project must be reopened before the next MCP save.

## Sync with the schematic

Footprints, values, nets, fields and DNP flags come from `kicad-cli sch export netlist` of `MiniSumo_DRV8874.kicad_sch`.

| Change | Parts |
| --- | --- |
| Removed | `J3`, `J4`; nets `VCC`, `VMOT_6V` |
| Added | `U18` AP63205 (TSOT-23-6), `U19` INA237 (`VSSOP-10_..._DGS0010A`), `U24` TS5A3167, `L1` (`L_APV_PNR4020`), `R4` 2512 shunt, `R5`, `R6`, `R9`, `R10` (DNP), `C32`-`C39`, `D1` SMBJ15A (DNP, `D_SMB`), `TP10` |
| Footprint replaced | `JP1`, `JP2` (0805 solder jumpers), `KEY1`, `KEY3` (SMD Hanxia), `R1`, `R3` (1206 to 0603), `C11`, `C13` (`CP_Elec_6.3x7.7` to `CP_Elec_10x10.5`) |
| Attributes | symbol path (UUID), `MPN`/`Manufacturer`/`LCSC`/`Description` fields, DNP and BOM flags as in the schematic (`R9`, `R10`, `D1` excluded from BOM) |
| Stale silk | Removed `LOGIC 5V`, `MOTOR 6V` and the top-silk `JP1` label. Moved `BAT` below the XT30 |

## Parity and net checks

| Check | Result |
| --- | --- |
| `kicad-cli pcb drc --schematic-parity` | 0 parity issues |
| Pins per `boards/DRV8874/nets.json` vs board pads | 256 / 256 match (249 on nets, 7 unconnected pins) |
| Nets per `nets.json` vs board | 53 / 53 match |
| Outline and four mounting holes | identical to the backup |
| Tracks / zones | 0 / 0 |

## Placement summary

Outline and mounting holes unchanged. Headers, `U15`, `DP0`, `U6`/`U7` (DRV8874PWP), `M1`/`M2`, `XT30U`, `TSOP`, `U13` stayed. The baseline had 47 same-side pairs below 0.5 mm (smallest 0.24 mm); all are now at or above 0.5 mm.

- Front, right: AP63205 buck block (`U18`, `L1`, `C32`/`C33` input, `C35`/`C36` output, `C34` boot) and the shunt block (`R4`, `U19`, `R5`, `R6`, `C38`) above the XT30. Same arrangement as the TA6586 board. `C37` (INA237 3.3 V) and `C15` (BAT_IN, 3.0 mm from XT30 pad 1) on the back. `TP10` (BAT_IN) on the back near the shunt.
- Back: `C11`, `C13` (10 x 10.5 mm cans) rotated to a horizontal row at the top (courtyards 13.4 x 11.1 mm), clear of the header through-hole pads (an earlier try 1.5 mm higher hit the header pads). `C14` unchanged at the bottom. `D1` (DNP) at the bottom right under the XT30 side.
- Charge-pump support: `C18`/`C19` (left driver) and `C20`/`C21` (right driver) stay in columns beside the HTSSOP at 2.6-4.3 mm from the pins. The right pair was moved in from 5-6 mm.
- Driver VM bypass: `C9` and `C10` moved to the back directly under pin 11 of `U6` / `U7` (0.6 / 0.5 mm from the pin, other layer). The front gap between the drivers was only 5.4 mm, too narrow for 0.5 mm spacing.
- GND under the thermal pads: pad 17 of `U6`/`U7` is on GND; no via or pour exists yet.
- Test points: `TP1`-`TP9` (back) keep their positions or move by at most 0.5 mm; `TP10` added. nSLEEP/`MOTOR_EN` is on pin 3 of both drivers and on `U15` pin 17; no part was placed between them.
- VBAT sense cluster (`R1`, `R3`, `U24`, `C31`, `C39`) moved to the back, inside the RP2040-Zero footprint area, and `R9`/`R10` too. The front space near `M2` was too tight.
- `JP1`, `JP2` stay on the back, open. `KEY1`, `KEY3` stay at the bottom edge on the front (2.2 mm from the edge). `M2` moved 0.35 mm left. Small nudges (0.1-1 mm) to reach 0.5 mm: `R8`, `R18`, `R19`, `R30`, `C10`, `C16`, `C20`, `C21`, `C22`, `C28`, `C29`, `R16`, `R20`, `R22`, `R23`, `TP8`, `TP9`, `U23`.

Pad-to-pad distances (centres, from the saved board):

| Loop | Distance |
| --- | ---: |
| `U6` pin 11 (VM) / pin 9 (GND) to `C9` | 0.6 / 2.6 mm |
| `U7` pin 11 (VM) / pin 9 (GND) to `C10` | 0.5 / 3.7 mm |
| `U6` CPH / CPL to `C18` | 2.8 / 3.1 mm |
| `U6` VCP / VM to `C19` | 4.3 / 2.9 mm |
| `U7` CPH / CPL to `C20` | 2.6 / 2.9 mm |
| `U7` VCP / VM to `C21` | 4.3 / 2.7 mm |
| `U18` VIN / GND to `C33` | 2.5 / 2.2 mm |
| `U18` VIN to `C32` (GND pad 7.7 mm away, needs a via) | 2.6 mm |
| `U18` SW to `L1` pad 1 | 3.0 mm |
| `L1` pad 2 to `C35` / `C36` | 4.4 / 4.6 mm |
| `U18` FB to `L1` pad 2 | 8.4 mm |
| `C34` to `U18` BST / SW | 2.2 / 3.6 mm |
| `U19` VBUS to `R4` pad 1 | 6.3 mm |
| `R6` pad 1 to `R4` pad 2 / `R5` pad 1 to `R4` pad 1 | 3.8 / 9.0 mm |
| `U19` 3.3 V pin to `C37` | 3.1 mm (other side) |
| `XT30U` pad 1 to `R4` / `C15` | 4.6 / 3.0 mm |
| `C11` / `C13` / `C14` to driver VM pin | 15.6 / 15.4 / 7.8 mm (through vias) |
| `D1` to `U7` VM pin | 13.7 mm |

## Clearance table (courtyard bounding boxes, same side)

| Side | Smallest gap | Pair | Count below 0.5 mm |
| --- | ---: | --- | ---: |
| Front | 0.502 mm | `3.3V_SEN` / `5V_SEN` (baseline headers) | 0 |
| Front, new or moved parts | 0.51 mm | `C18` / `C19`, `C20` / `C21` | |
| Back | 0.507 mm | `TP9` / `U22` | 0 |

Baseline minimum before this step was 0.24 mm (`JP1` / `U22`, back). Gaps are bounding boxes of the saved courtyards. They do not include plug or cable envelopes, the OLED module body or tolerance. Parts without a fab outline (RP2040-Zero, HC-06, OLED, XT30, headers, TSOP) were checked by courtyard only.

## DRC (KiCad 10.0.9, all severities, with parity)

Files: [JSON](../drc/MiniSumo_DRV8874_rev21_placement.drc.json), [report](../drc/MiniSumo_DRV8874_rev21_placement.drc.rpt). Pictures: [front](img/drv8874-rev21-placement-front.png), [back](img/drv8874-rev21-placement-back.png) (black and white courtyard and fab views).

| Class | Count |
| --- | ---: |
| Errors (courtyard overlap, clearance, short, mask bridge, PTH in courtyard) | 0 |
| Unrouted connections | 196 (expected, no copper) |
| Schematic parity | 0 |
| Warnings | 146 |

Warnings: `lib_footprint_issues` 64 (project `fp-lib-table` has no KiCad standard libraries, baseline condition), `lib_footprint_mismatch` 6 (imported EasyEDA footprints, baseline), `silk_overlap` 35, `silk_over_copper` 32, `text_height` 7, `silk_edge_clearance` 2 (both `U15` silk, baseline). The baseline had 47 warnings; more reference texts on a denser board account for the rise. Silkscreen cleanup was not done.

## Open items

1. Bulk caps `C11`, `C13`, `C14` are 10 x 10.5 mm; height against the chassis not checked.
2. `C11`/`C13` sit under the header rows on the back. DRC is clean, but the header solder tails on the back were not considered.
3. `U19` Kelvin sensing: `R5` is 9.0 mm from `R4` pad 1 (`R5` and `R6` are on the right of the shunt, `U19` in the middle). Route `R5`/`R6` as a pair from the `R4` pads on the first pass, or move `R5` next to the left pad of `R4` (needs a part move).
4. `C32` GND pad is 7.7 mm from `U18` GND; needs a stitching via. AP63205 layout recommendation not read against this placement.
5. Charge-pump caps are 2.6-4.3 mm from the pins, longer than a tight layout. The 2.05 mm column beside the HTSSOP cannot be closer with 0.5 mm spacing. Route them first.
6. `C9`/`C10` sit on the back under the VM pins: they need vias at the pin, and the GND return goes through the thermal pad (pad 17) vias; none exist yet. `D1` (DNP) is 13.7 mm from the VM pin.
7. Thermal pad copper, vias and the current-limit setpoint (about 1.5 A per channel, schematic) are not placed or checked.
8. `nSLEEP` (`MOTOR_EN`) delay on wake-up is a firmware item (`JOLTIK-52`-`60`).
9. DRC does not check the physical OLED body over `DP0`, the `5V_SEN` header height or the `HC-06` outline. Mechanical check needed.
10. `KEY1`/`KEY3` chassis access and `JP1`/`JP2` hand-bridging remain owner checks.
11. `lib_footprint_issues` needs the KiCad standard libraries in `fp-lib-table`, or footprints embedded. Not changed (the table is shared with TA6586).
12. Net classes, stackup and copper widths are not set. Power-trace width and via count are still to calculate before routing.

## Not verified

No bench data, no thermal or current check, no 3D check, no fabricator DFM check. The placement was checked only against KiCad courtyards, parity and DRC. The R1/R3/U24/C31/C39 and R9/R10 moves to the back were not checked against the RP2040-Zero module body or its pin tails.
