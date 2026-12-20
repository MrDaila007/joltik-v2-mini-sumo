---
key: JOLTIK-54
title: Remap opponent sensors GP10-GP13 and add center sensor FC (GP9)
status: todo
priority: high
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T15:36:51.352Z
---

# JOLTIK-54: Remap opponent sensors GP10-GP13 and add center sensor FC (GP9)

- Status: `todo`
- Priority: `high`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Fix the permuted opponent sensor pins and add the fifth center sensor `FC` to match Rev 2.1 hardware.

## Pin mapping (active-low)
- `GP10`: `FR` (front-right, was read as `L`)
- `GP11`: `FL` (front-left, was read as `R`)
- `GP12`: `R` (side-right, was read as `FL`)
- `GP13`: `L` (side-left, was read as `FR`)
- `GP9`: `FC` (front-center via `U16` + `R16` 0 Ω)

Update `sensors.c/h`, `combat.c`, `display.c`, `shell_cmds.c`, and target overlay.

## Sources
- `PCB/reports/review/rev21-interface-verification.md`
- `journal/decisions/2026-12-20-rev21-architecture-lock.md`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

### 2026-12-20T15:36:51.353Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to Todo by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)
