---
key: JOLTIK-55
title: Remove GP9 servo PWM output conflict
status: todo
priority: high
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T15:36:51.436Z
---

# JOLTIK-55: Remove GP9 servo PWM output conflict

- Status: `todo`
- Priority: `high`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Remove `servo_node` / `PWM_4B_P9` / `servo_init()` / `cmd_servo` from the Rev 2.1 target build because `GP9` is wired directly to the center sensor buffer `U16` through `R16` (0 Ω).

## Acceptance
- No PWM output or pull drives `GP9` in Rev 2.1 firmware.
- `GP8` (PWM 4A) is no longer pinned to 50 Hz by `GP9` (4B).
- If a plow servo returns in a future revision, allocate a separate GPIO and fresh PWM slice.

## Sources
- `PCB/reports/review/rev21-interface-verification.md`
- `journal/decisions/2026-12-20-rev21-architecture-lock.md`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

### 2026-12-20T15:36:51.436Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to Todo by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)
