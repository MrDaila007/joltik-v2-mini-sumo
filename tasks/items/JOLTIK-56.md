---
key: JOLTIK-56
title: Fix KEY1 polarity, wire GP4 START, and make countdown abortable
status: todo
priority: high
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T15:36:51.518Z
---

# JOLTIK-56: Fix KEY1 polarity, wire GP4 START, and make countdown abortable

- Status: `todo`
- Priority: `high`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Fix button polarity and integrate external `START` handling matching Rev 2.1 hardware (`GP15` `KEY1` and `GP4` `START_MODULE:3` + `KEY3`).

## Requirements
- Change `KEY1` (`GP15`) from `GPIO_ACTIVE_HIGH` to `GPIO_ACTIVE_LOW` (external `R2` 10 kΩ pull-up, switch closes to GND).
- Add `GP4` (`START`) active-low input (`R8` 10 kΩ pull-up, `KEY3` + `START_MODULE:3` open-drain).
- Define idle, arm, start, and stop arbitration across `KEY1`, `KEY3`, external start module, and RC5.
- Replace blocking `k_msleep(1000)` × 5 countdown in `main.c` so stop requests abort immediately and disable `MOTOR_EN`.

## Sources
- `FIRMWARE/joltik_v2_zephyr/src/button.c`
- `FIRMWARE/joltik_v2_zephyr/src/main.c`
- `PCB/reports/review/rev21-interface-verification.md`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

### 2026-12-20T15:36:51.518Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to Todo by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)
