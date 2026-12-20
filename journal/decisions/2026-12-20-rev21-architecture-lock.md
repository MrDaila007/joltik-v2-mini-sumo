---
date: 2026-12-20
type: decision
area: pcb
status: accepted
tags:
  - decision
---

# Rev 2.1 architecture lock (owner sign-off)

## Context

Following the four parallel Rev 2.1 reviews (`JOLTIK-39`, `JOLTIK-40`, `JOLTIK-42`, `JOLTIK-43`), the owner answered the architecture gate on 2026-12-20 to unblock schematic updates (`JOLTIK-41`) and coordinated firmware fixes.

## Decisions

1. **Battery range (both variants — `2S–3S LiHV`).** Both `DRV8874` and `TA6586` target `2S–3S LiHV` (up to `13.05 V` at full charge, `4.35 V/cell`).
   - **Accepted risk:** `TA6586` has only `0.95 V` of operating headroom at `3S` full charge (`14 V` operating max, `15 V` absolute max). Replace baseline `10 V` bulk capacitors (`C11`, `C13`) with `25 V+` parts, evaluate raw-rail spike/regen protection, enforce controlled braking/reversal dwell, and verify bridge VM peaks on the bench before sustained `3S` operation.
2. **Onboard 5 V buck regulator (`AP63205WU-7`, `C2071056`).** Owner delegated choice to a popular IC or a Matek module. Selected **Diodes `AP63205WU-7` (`C2071056`, `TSOT-23-6`)** over the Matek `MBEC2A` module because the documented `MBEC2A` minimum input is `7 V` (unsuitable under loaded `2S` sag), whereas `AP63205WU-7` operates across `3.8–32 V`, fixed `5 V`, `2 A`, spread-spectrum `1.1 MHz`, `18,880` units in JLCPCB snapshot (`2026-12-20T12:02:37Z`, `$0.4608` @ 1+, Active on DigiKey), with no external feedback divider.
   - Qualified backup: `LMR51420XDDCR` (`C5246146`, `36 V`, `−40..+150 °C TJ`) if thermal or surge margin requires it.
3. **Shared I²C bus and `START` pinout.**
   - `GP2` = `I²C1_SDA`, `GP3` = `I²C1_SCL` (hardware `I²C1`, shared between `DP0` OLED `0x3C`/`0x3D` and `INA238` `0x40`, with `3.3 V` pull-up pads).
   - `GP4` = `START` (`START_MODULE:3` and `KEY3` to GND, `R8` `10 kΩ` pull-up to `3.3 V`). This also matches Rev 1's `START` pin.
   - Hardware conflict check: `GP5/GP6` (`BIN_L`/`AIN_L`, PWM `2B`/`3A`), `GP7/GP8` (`BIN_R`/`AIN_R`, PWM `3B`/`4A`), `GP9` = center sensor `FC` only (servo PWM removed), `GP10–GP13` = `FR/FL/R/L`, `GP14` = `TSOP` with `100 Ω / 1 µF` RC filter, `GP15` = `KEY1` (active-low), `GP27` = `MOTOR_EN`, `GP28/GP29` = `LINE_R/LINE_L`.
4. **Pack voltage ADC (`VBAT → GP26`) kept with isolation.** Although `INA238` `VBUS` (`0–85 V`) covers pack voltage monitoring, pins are available so keep the `GP26` divider as an independent reading and add a default-off, powered-off-protected isolation switch between the divider and `GP26` to prevent back-driving `GP26` above `IOVDD` when `3.3 V` is absent (including `JP2` open).

## Consequences

- **Verified BOM substitutions (`2026-12-20`):** Live `pcbparts` checks showed `INA238AIDGSR` (`C2868250`) has only `1 pc` at `$24.71` and no Zephyr v4.3.0 binding, and `Ohmite PCS2512FR0020ET` is absent from the JLCPCB snapshot. Substituted pin-compatible **`INA237AIDGSR` (`C2864837`, 10,893 pcs, `$1.85`, native Zephyr `ti,ina237`)** and **`YAGEO PA2512FKE7W0R002E` (`C728306`, 27,828 pcs, `$0.17`, `2 mΩ 2 W 1% ±50 ppm/°C`)**, plus `39 kΩ / 10 kΩ` divider (`0.528 V` margin at `3S` full) with `TS5A3167DBVR` (`C128416`) powered-off isolation and `25 V` low-ESR bulk caps (`C3445246`). Full table: [Rev 2.1 schematic delta and BOM](../../PCB/docs/review/rev21-schematic-delta-bom.md).
- `JOLTIK-41` (Rev 2.1 schematic update for both variants) now has a complete JLCPCB-verified BOM and local datasheets (`Diodes-AP63205-datasheet.pdf`, `TI-INA237-datasheet.pdf`, `TI-TS5A3167-datasheet.pdf`). Both EasyEDA `.json` and native KiCad `.kicad_sch` files were updated. [Schematic check](../../PCB/reports/review/rev21-schematic-check.md).
- Firmware (`FIRMWARE/joltik_v2_zephyr/`) must be updated to match: add `GP27` `MOTOR_EN`, fix reverse drive `(1, PWM)` braking bug, remap `GP10–GP13` (`FR/FL/R/L`), remove `GP9` servo output, switch `KEY1` active-low, wire `GP4` `START`, enable hardware `I²C1` (`GP2/GP3`) for SSD1306 + INA237, and add `GP26` ADC0.

## Links

- Daily: [[daily/2026-12-20]]
- [Motor power qualification](../../PCB/reports/review/rev21-motor-power-qualification.md)
- [5 V regulator review](../../PCB/reports/review/rev21-5v-regulator-review.md)
- [Battery telemetry review](../../PCB/reports/review/rev21-battery-telemetry-review.md)
- [Interface verification](../../PCB/reports/review/rev21-interface-verification.md)
- [Rev 1 hardware review](../../PCB/docs/review/rev1-hardware-review.md)
