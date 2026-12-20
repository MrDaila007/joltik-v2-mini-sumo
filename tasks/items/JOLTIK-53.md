---
key: JOLTIK-53
title: Fix H-bridge drive() truth table, reversal dwell, and PWM frequency
status: todo
priority: high
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T15:36:51.262Z
---

# JOLTIK-53: Fix H-bridge drive() truth table, reversal dwell, and PWM frequency

- Status: `todo`
- Priority: `high`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Replace the incompatible `(dir, PWM)` logic in `motors.c` that outputs `(1, PWM)` in reverse (braking during HIGH phase and 100% brake at `-255`).

## Requirements
- Drive one bridge input with PWM and hold the other LOW for each polarity (both LOW = coast/neutral).
- Configure `GP5` (2B), `GP6` (3A), `GP7` (3B), `GP8` (4A) cleanly without shared-slice servo constraint.
- Add explicit neutral/coast dwell before polarity reversal (required to limit `TA6586` voltage spikes on `3S LiHV`).
- Raise PWM frequency from 50 Hz servo rate (e.g., 20 kHz, verify switching losses and audible noise for both `TA6586` and `DRV8874`).

## Sources
- `FIRMWARE/joltik_v2_zephyr/src/motors.c`
- `PCB/reports/review/rev21-interface-verification.md`
- `PCB/reports/review/rev21-motor-power-qualification.md`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

### 2026-12-20T15:36:51.262Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to Todo by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)
