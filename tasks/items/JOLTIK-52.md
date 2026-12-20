---
key: JOLTIK-52
title: Add GP27 MOTOR_EN sequencing and safe disabled defaults
status: todo
priority: high
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T15:36:51.176Z
---

# JOLTIK-52: Add GP27 MOTOR_EN sequencing and safe disabled defaults

- Status: `todo`
- Priority: `high`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Add explicit control for `MOTOR_EN` (`GP27`, active-high) across boot, reset, fault, stop, and programming states.

## Requirements
- Keep bridges disabled (`GP27` LOW) until inputs are neutral and rails are stable.
- For `DRV8874`, wait ≥1 ms maximum wake time after asserting `nSLEEP` (`GP27`) before commanding motion; verify wake at 3.3 V logic.
- For `TA6586`, keep `MOTOR_OE_N` disabled via `Q1` until deliberate arm; verify safe behavior during rail ramp/loss.
- Re-disable `GP27` on software stop, init failure, or fault path.

## Sources
- `PCB/reports/review/rev21-interface-verification.md`
- `journal/decisions/2026-12-20-rev21-architecture-lock.md`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

### 2026-12-20T15:36:51.176Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to Todo by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)
