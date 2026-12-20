---
key: JOLTIK-39
title: Qualify battery, motors, and bridges for direct pack power
status: in_progress
priority: none
due_date: 
parent_key: 
labels: PCB
updated_at: 2026-12-20T15:04:51.138Z
---

# JOLTIK-39: Qualify battery, motors, and bridges for direct pack power

- Status: `in_progress`
- Priority: `none`
- Labels: PCB
- Parent: (none)
- Due: (none)

## Description

Confirm battery and motor variants. Establish driver compatibility, startup and stall current, reversal and braking transients, and allowable supply rise. Use the resulting current budget to size protection.

## Sources

- [PCB/HANDOFF.md](<PCB/HANDOFF.md>)
- [PCB/reports/review/2026-12-20-variant-routing-baseline.md](<PCB/reports/review/2026-12-20-variant-routing-baseline.md>)
- [journal/decisions/2026-12-20-rev21-battery-only-power.md](<journal/decisions/2026-12-20-rev21-battery-only-power.md>)

## Subtasks

(none)

## Comments

### 2026-12-20T15:04:51.143Z · system · Tasks

Status changed to In Progress · dispatched to Codex · High (Worktree)

### 2026-12-20T15:04:51.144Z · system · Tasks

Dispatched to Codex · High (Worktree)

### 2026-12-20T15:04:54.334Z · system · Tasks

Thread "JOLTIK-39 · Qualify battery, motors, and bridges for direct pack power" failed · db12d6c8-9f91-4271-a666-e1ef1a406c00

### 2026-12-20T15:08:07.646Z · agent · agent (db12d6c8-9f91-4271-a666-e1ef1a406c00)

Milestone: reviewed the Rev 2.1 baseline and manufacturer data. The specified motor is Pololu #3063; actual pack SKUs and installed motor identity remain open. Full 3S LiHV leaves only 0.95 V to the TA6586 operating ceiling. DRV8874 has rail margin and an approximately 1.5 A nominal current threshold, with motor pulse and regeneration limits still to qualify.

### 2026-12-20T15:10:20.612Z · system · Tasks

Thread "JOLTIK-39 · Qualify battery, motors, and bridges for direct pack power" failed · db12d6c8-9f91-4271-a666-e1ef1a406c00

### 2026-12-20T15:17:44.959Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Recovered draft blocked by Codex auto-review usage limit and saved to `PCB/reports/review/rev21-motor-power-qualification.md` in main checkout. Key gate: DRV8874 on 2S first (3S DRV8874-only with current limit/dwell/sink); TA6586 2S-only (3S leaves 0.95 V to 14 V operating ceiling). C11/C13 (10 V) must be replaced on raw-pack rail. Waiting on owner approval + actual pack/motor SKUs.

### 2026-12-20T15:20:55.951Z · system · Tasks

No activity for 10 minutes: nudged the agent once. If nothing moves, this task goes to Needs you as Stopped.

### 2026-12-20T15:20:57.521Z · system · Tasks

Thread "JOLTIK-39 · Qualify battery, motors, and bridges for direct pack power" failed · db12d6c8-9f91-4271-a666-e1ef1a406c00

### 2026-12-20T15:27:09.426Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Owner decision recorded (`journal/decisions/2026-12-20-rev21-architecture-lock.md`): both TA6586 and DRV8874 target 2S–3S LiHV (up to 13.05 V). Accepted 0.95 V TA6586 operating margin risk — 25 V+ bulk caps, spike/regen protection, controlled braking, and bench waveform check remain mandatory gates.

### 2026-12-20T16:21:09.265Z · system · Tasks

Thread "JOLTIK-39 · Qualify battery, motors, and bridges for direct pack power" completed — final message posted · db12d6c8-9f91-4271-a666-e1ef1a406c00
