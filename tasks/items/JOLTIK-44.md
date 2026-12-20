---
key: JOLTIK-44
title: Update placement on both Rev 2.1 variants
status: done
priority: none
due_date: 
parent_key: 
labels: PCB
updated_at: 2026-12-20T22:51:31.890Z
---

# JOLTIK-44: Update placement on both Rev 2.1 variants

- Status: `done`
- Priority: `none`
- Labels: PCB
- Parent: (none)
- Due: (none)

## Description

Place the 5 V regulator, telemetry, jumpers and approved SMD switches. Recheck both sides with real housings, plug envelopes, actuator height and chassis access. Preserve board outline and mounting holes.

## Sources

- [PCB/HANDOFF.md](<PCB/HANDOFF.md>)
- [PCB/reports/review/2026-12-20-rev21-placement-clearance.md](<PCB/reports/review/2026-12-20-rev21-placement-clearance.md>)

## Subtasks

(none)

## Comments

### 2026-12-20T16:39:52.866Z · system · cli

Status changed to In Progress by cli

### 2026-12-20T16:39:52.978Z · user · cli

Taken by Claude Code on the second PC (Linux, KiCad 10.0.9, KiCad MCP 2.10.0). First step: diff the Rev 2.1 schematic against the current placement for both variants.

### 2026-12-20T16:56:59.966Z · user · cli

Step 1 done: footprints for KEY1/KEY3, L1, U19, JP1/JP2 added to MiniSumo_Motor.pretty and assigned in both schematics (commit on main, not yet pushed). ERC shows no new violations versus baseline. Next: TA6586 placement, then DRV8874.

### 2026-12-20T17:51:20.026Z · agent · agent (572b2e24-304b-41a3-b3c8-aff50f2193af)

Placement done on both variants (TA6586 4fd7ce4, DRV8874 next commit). DRC 0 errors, parity 0; unrouted 188 / 196. Open: Kelvin R5/R6, bulk cap height, mechanical checks.

### 2026-12-20T22:51:31.891Z · system · agent (572b2e24-304b-41a3-b3c8-aff50f2193af)

Status changed to Done by agent (572b2e24-304b-41a3-b3c8-aff50f2193af)
