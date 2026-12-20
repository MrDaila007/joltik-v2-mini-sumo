---
key: JOLTIK-43
title: Verify Rev 2.1 sensor, USB and firmware interfaces
status: in_progress
priority: none
due_date: 
parent_key: 
labels: PCB
updated_at: 2026-12-20T15:05:08.731Z
---

# JOLTIK-43: Verify Rev 2.1 sensor, USB and firmware interfaces

- Status: `in_progress`
- Priority: `none`
- Labels: PCB
- Parent: (none)
- Due: (none)

## Description

Check JP1 selection, JP2 isolation, sensor harness pin order and logic margins, TSOP RC filter, START interface, OLED/telemetry bus and GP27 MOTOR_EN in firmware. Check physical motor direction during bring-up.

## Sources

- [PCB/HANDOFF.md](<PCB/HANDOFF.md>)
- [PCB/reports/review/2026-12-20-variant-routing-baseline.md](<PCB/reports/review/2026-12-20-variant-routing-baseline.md>)
- [PCB/docs/review/hardware-review-2026-12-20.md](<PCB/docs/review/hardware-review-2026-12-20.md>)

## Subtasks

(none)

## Comments

### 2026-12-20T15:05:08.785Z · system · Tasks

Status changed to In Progress · dispatched to Codex · High (Worktree)

### 2026-12-20T15:05:08.788Z · system · Tasks

Dispatched to Codex · High (Worktree)

### 2026-12-20T15:05:12.907Z · system · Tasks

Thread "JOLTIK-43 · Verify Rev 2.1 sensor, USB and firmware interfaces" failed · 881c0f7d-7991-4c61-810b-bb700b3a2186

### 2026-12-20T15:07:38.068Z · agent · agent (881c0f7d-7991-4c61-810b-bb700b3a2186)

Read the live Rev 2.1 handoff and owner decisions. The saved placements still contain J3/J4 and header jumpers. The firmware audit already shows no GP27 enable path, a START polarity mismatch, and conflicting OLED hardware-I²C functions on GP3/GP4. I am verifying the exact pad mapping and electrical limits on both variants.

### 2026-12-20T15:10:00.735Z · agent · agent (881c0f7d-7991-4c61-810b-bb700b3a2186)

Live EasyEDA wire graphs, KiCad pads and saved net snapshots agree for all 202 TA6586 and 212 DRV8874 pin entries. Fresh DRC reproduced 0 errors and 148/154 unrouted items. Target build and native tests ran. The generated target tree has no SSD1306 node. The four outer Zephyr sensor labels are permuted, GP9 servo PWM conflicts with center sensor output, and current motor PWM/direction logic does not match the saved two-input truth tables. The report will carry the I²C decision and bring-up tests for the owner and telemetry workstream.

### 2026-12-20T15:12:30.843Z · system · Tasks

Thread "JOLTIK-43 · Verify Rev 2.1 sensor, USB and firmware interfaces" failed · 881c0f7d-7991-4c61-810b-bb700b3a2186

### 2026-12-20T15:17:45.224Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Recovered draft blocked by Codex auto-review usage limit and saved to `PCB/reports/review/rev21-interface-verification.md` in main checkout. EasyEDA vs KiCad pads match (202/202 TA6586, 212/212 DRV8874); DRC 0 errors / 148 & 154 unrouted. Motion-blocking Zephyr bugs recorded: missing GP27 `MOTOR_EN`, `(1,PWM)` reverse braking bug, permuted outer sensors GP10–13, GP9 servo PWM colliding with center sensor, active-high KEY1 polarity, missing `ssd1306` node. Waiting on owner I²C/START decision and firmware fix authorization.

### 2026-12-20T15:22:55.944Z · system · Tasks

No activity for 10 minutes: nudged the agent once. If nothing moves, this task goes to Needs you as Stopped.

### 2026-12-20T15:22:57.871Z · system · Tasks

Thread "JOLTIK-43 · Verify Rev 2.1 sensor, USB and firmware interfaces" failed · 881c0f7d-7991-4c61-810b-bb700b3a2186

### 2026-12-20T15:23:04.494Z · system · Tasks

Thread "JOLTIK-43 · Verify Rev 2.1 sensor, USB and firmware interfaces" completed — final message posted · 881c0f7d-7991-4c61-810b-bb700b3a2186

### 2026-12-20T15:27:09.704Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Owner approved conflict-free pinout (`GP2/GP3` I²C1, `GP4` START matching Rev 1, `GP9` FC only with no servo). Firmware fixes in `FIRMWARE/joltik_v2_zephyr/` are unblocked.
