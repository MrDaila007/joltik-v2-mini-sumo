---
date: 2026-12-20
type: change
area: pcb
status: accepted
tags:
  - change
  - pcb
---

# Rev 2.1 schematic update

## Why

`JOLTIK-41` needed both motor-driver variants updated to the locked battery-only architecture before placement and copper work.

## Files

- Regenerated `PCB/boards/TA6586/` and `PCB/boards/DRV8874/` EasyEDA JSON, `nets.json`, and native KiCad 10 schematics.
- Added per-variant `MiniSumo.kicad_sym` libraries and `sym-lib-table`.
- Added generator `PCB/scripts/gen_rev21_schematic.py`.
- Saved [schematic check](../../PCB/reports/review/rev21-schematic-check.md) and ERC reports.

## Result

Both schematics match the designed Rev 2.1 netlist. KiCad ERC is 0 errors and 0 warnings. PCB copper and placement were not changed.

## Verification

- EasyEDA pin-net match: TA6586 244 pins, DRV8874 256 pins.
- KiCad XML netlist match: 244/244 and 256/256.
- ERC: [TA6586](../../PCB/reports/erc/MiniSumo_TA6586_rev21.erc.json), [DRV8874](../../PCB/reports/erc/MiniSumo_DRV8874_rev21.erc.json).

## Links

- Daily: [[daily/2026-12-20]]
- Decision: [[decisions/2026-12-20-rev21-architecture-lock]]
