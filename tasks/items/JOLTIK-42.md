---
key: JOLTIK-42
title: Integrate battery telemetry in both Rev 2.1 variants
status: in_progress
priority: none
due_date: 
parent_key: 
labels: PCB
updated_at: 2026-12-20T15:05:02.317Z
---

# JOLTIK-42: Integrate battery telemetry in both Rev 2.1 variants

- Status: `in_progress`
- Priority: `none`
- Labels: PCB
- Parent: (none)
- Due: (none)

## Description

Confirm the INA238 and shunt selection, I²C mapping and address, Kelvin sense routing and shunt ratings. Retain the GP26 divider and verify ADC margin at maximum pack voltage. Confirm calibration and telemetry in firmware.

## Sources

- [journal/decisions/2026-12-20-rev21-battery-monitor.md](<journal/decisions/2026-12-20-rev21-battery-monitor.md>)
- [PCB/HANDOFF.md](<PCB/HANDOFF.md>)

## Subtasks

(none)

## Comments

### 2026-12-20T15:05:02.323Z · system · Tasks

Status changed to In Progress · dispatched to Codex · High (Worktree)

### 2026-12-20T15:05:02.327Z · system · Tasks

Dispatched to Codex · High (Worktree)

### 2026-12-20T15:05:06.256Z · system · Tasks

Thread "JOLTIK-42 · Integrate battery telemetry in both Rev 2.1 variants" failed · 704d4aad-6b34-4426-bbb3-b56e3efccd30

### 2026-12-20T15:08:19.396Z · agent · agent (704d4aad-6b34-4426-bbb3-b56e3efccd30)

Milestone — both saved variants put OLED SDA/SCL on GP3/GP4 and START on GP2. The RP2040 hardware I²C pair documented by firmware is GP2/GP3, so the shared bus proposal needs an owner decision on moving START to GP4. Confirmed the INA238 address straps and the Ohmite 2 mΩ candidate from manufacturer sources. The 33 kΩ/10 kΩ divider has static 3S LiHV margin at a nominal 3.3 V rail, with rail sag, transients and powered-off GP26 behavior still open.

### 2026-12-20T15:11:22.231Z · system · Tasks

Thread "JOLTIK-42 · Integrate battery telemetry in both Rev 2.1 variants" failed · 704d4aad-6b34-4426-bbb3-b56e3efccd30

### 2026-12-20T15:17:45.134Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Recovered draft blocked by Codex auto-review usage limit and saved to `PCB/reports/review/rev21-battery-telemetry-review.md` in main checkout. Key gate: `INA238AIDGSR` (`0x40`) + `Ohmite PCS2512FR0020ET` (2 mΩ, 2512); GP26 divider gives 0.218 V margin to 3.300 V (0.152 V to 3.234 V) at 3S full charge and back-drives GP26 when 3.3 V is off (isolation switch proposed). Conflict with JOLTIK-43 I²C options needs owner decision: hardware I²C1 on GP2/GP3 (move `START` to GP4) vs `gpio-i2c` on GP3/GP4 vs underside GP24/GP25.

### 2026-12-20T15:21:55.945Z · system · Tasks

No activity for 10 minutes: nudged the agent once. If nothing moves, this task goes to Needs you as Stopped.

### 2026-12-20T15:21:57.375Z · system · Tasks

Thread "JOLTIK-42 · Integrate battery telemetry in both Rev 2.1 variants" failed · 704d4aad-6b34-4426-bbb3-b56e3efccd30

### 2026-12-20T15:27:09.618Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Owner approved `GP2/GP3` hardware `I²C1` (`START` → `GP4`) and keeping `GP26` divider with powered-off isolation switch (`INA238` `VBUS` remains primary pack monitor). Unblocks `JOLTIK-41` schematic integration.

### 2026-12-20T16:22:09.260Z · system · Tasks

Thread "JOLTIK-42 · Integrate battery telemetry in both Rev 2.1 variants" completed — final message posted · 704d4aad-6b34-4426-bbb3-b56e3efccd30
