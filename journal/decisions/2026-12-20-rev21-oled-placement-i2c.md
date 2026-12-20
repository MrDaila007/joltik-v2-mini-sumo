---
date: 2026-12-20
type: decision
area: pcb
status: accepted
tags:
  - decision
  - pcb
---

# OLED over the power area and I2C pull-ups

## Context

The 0.91" OLED module body sits over U18, U19, C35 and C37 on the front side to use the board area. The owner accepted this on 2026-12-20 and asked to check the I2C pull-ups.

## Decision

Keep the OLED placement. The `SDA`/`SCL` nets connect only DP0 (OLED), U15 (RP2040-Zero), U19 (INA237) and the pull-up pads `R9`/`R10` (4.7 kΩ to 3.3 V, currently DNP). No other pull-up exists on either board.

The INA237 has no internal pull-ups. Unless the OLED module carries its own, the bus has no pull-ups and will not work. Measure the module's onboard pull-ups before the first power-up. If the module has none, or less than about 4.7 kΩ in total is needed, populate `R9`/`R10`. Do not populate them if the module already has pull-ups of similar value (parallel values lower the resistance). The module's pull-up values and the bus capacitance are unverified.

## Consequences

- Keep `R9`/`R10` footprints on both boards.
- The module must clear the tall parts under it (U18, L1 nearby): check height with the actual module. Unverified.
- JOLTIK-57 (firmware I2C1) assumes working pull-ups.

## Links

- [[decisions/2026-12-20-rev21-battery-monitor]]
