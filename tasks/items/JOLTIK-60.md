---
key: JOLTIK-60
title: Update firmware unit tests and run Rev 2.1 bring-up checks
status: todo
priority: medium
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T15:36:51.878Z
---

# JOLTIK-60: Update firmware unit tests and run Rev 2.1 bring-up checks

- Status: `todo`
- Priority: `medium`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Update `native_sim` tests for the Rev 2.1 hardware contract and run firmware-side bench verification on both assembled variants (coordinate with `JOLTIK-51`).

## Unit tests
- Update `test_motors.c` for two-input PWM truth table, `GP27` enable sequencing, and reversal dwell.
- Update `test_sensors.c` for `FR/FL/R/L/FC` (`GP10–13`, `GP9`) and `ADC0` `VBAT` scaling.
- Remove/gate `test_servo.c` and add button/START/abortable-countdown coverage.

## Bench checks
- Verify physical wheel direction (`M2` = left, `M1` = right) at low duty, wheels off ground.
- Scope `GP27`, `AIN/BIN`, `MOTOR_OE_N` (`TA6586`), `nSLEEP` (`DRV8874`) during cold start, reset, fault, stop, and BOOTSEL.
- Verify `TSOP` RC5 reception with all 5 Cytron emitters and motors running.
- Verify `I2C1` waveforms and `INA237` readings with and without `SSD1306` attached.

## Sources
- `PCB/reports/review/rev21-interface-verification.md`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

### 2026-12-20T15:36:51.878Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to Todo by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)
