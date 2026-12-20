---
key: JOLTIK-41
title: Update both Rev 2.1 power schematics
status: in_progress
priority: none
due_date: 
parent_key: 
labels: PCB
updated_at: 2026-12-20T15:27:09.790Z
---

# JOLTIK-41: Update both Rev 2.1 power schematics

- Status: `in_progress`
- Priority: `none`
- Labels: PCB
- Parent: (none)
- Due: (none)

## Description

Remove J3/J4, implement the XT30 battery feed and onboard 5 V regulator, retain USB isolation and verify decoupling and capacitor ratings. Recheck TA6586 reset behavior and DRV8874 sleep, limit and charge-pump connections.

## Sources

- [PCB/HANDOFF.md](<PCB/HANDOFF.md>)
- [PCB/reports/review/2026-12-20-variant-routing-baseline.md](<PCB/reports/review/2026-12-20-variant-routing-baseline.md>)

## Subtasks

(none)

## Comments

### 2026-12-20T15:27:09.791Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to In Progress by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

### 2026-12-20T15:27:09.893Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Unblocked by owner architecture lock (`journal/decisions/2026-12-20-rev21-architecture-lock.md`). Starting exact BOM/part selection and schematic delta prep for both TA6586 and DRV8874.

### 2026-12-20T15:28:55.050Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Completed JLCPCB-verified schematic delta & BOM package (`PCB/docs/review/rev21-schematic-delta-bom.md`) and downloaded manufacturer PDFs (`Diodes-AP63205-datasheet.pdf`, `TI-INA237-datasheet.pdf`, `TI-TS5A3167-datasheet.pdf`). Critical sourcing catches: `INA238AIDGSR` has 1 pc @ $24.71 → switched to pin-compatible `INA237AIDGSR` (`C2864837`, 10,893 pcs, $1.85, native Zephyr `ti,ina237`); Ohmite shunt → `YAGEO PA2512FKE7W0R002E` (`C728306`, 27,828 pcs, $0.17); `C11`/`C13` 10 V → `KNSCHA FZ470UF25V90RV0113` (`C3445246`, 25 V, 90 mΩ); `R1` 33k → 39k Basic (`C23153`) for 0.528 V margin at 3S full + `TS5A3167DBVR` (`C128416`) isolation. Next: decide EasyEDA `.json` update vs native KiCad `.kicad_sch`.

### 2026-12-20T15:41:43.836Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Owner confirmed continuation. Starting Rev 2.1 schematic updates in the live checkout for both TA6586 and DRV8874: EasyEDA `.json`, `nets.json`, and native KiCad `.kicad_sch`. Copper and placement stay untouched until schematic checks pass.

### 2026-12-20T15:49:00.585Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Updated both Rev 2.1 schematics in the live checkout. Copper and placement were not edited.

- EasyEDA JSON, `nets.json`, and native KiCad 10 `.kicad_sch` for TA6586 and DRV8874
- EasyEDA pin-net match: TA6586 244 pins / 49 nets, DRV8874 256 pins / 53 nets
- KiCad ERC: 0 errors, 0 warnings on both variants
- KiCad XML netlist vs designed netlist: 244/244 and 256/256
- Report: `PCB/reports/review/rev21-schematic-check.md`

Open before placement (`JOLTIK-44` / `JOLTIK-45`): KEY1/KEY3 KiCad footprints, L1 land pattern, INA237 VSSOP land pattern, 0805 solder-jumper geometry. Saved boards still have J3/J4, so schematic-to-PCB parity will fail until placement is updated.

Firmware JOLTIK-52–60 remain queued. Zephyr v4.4.0 stays the firmware target.
