---
key: JOLTIK-47
title: Route and verify the Rev 2.1 TA6586 board
status: done
priority: none
due_date: 
parent_key: 
labels: PCB
updated_at: 2026-12-21T00:29:04.366Z
---

# JOLTIK-47: Route and verify the Rev 2.1 TA6586 board

- Status: `done`
- Priority: `none`
- Labels: PCB
- Parent: (none)
- Due: (none)

## Description

Route power, driver support and signals after review. Keep a continuous logic and sensor reference, verify current returns and heat spreading, refill zones and run final DRC until all intended connections are routed.

## Sources

- [PCB/HANDOFF.md](<PCB/HANDOFF.md>)
- [PCB/reports/review/2026-12-20-variant-routing-baseline.md](<PCB/reports/review/2026-12-20-variant-routing-baseline.md>)

## Subtasks

(none)

## Comments

### 2026-12-20T22:51:32.122Z · system · agent (572b2e24-304b-41a3-b3c8-aff50f2193af)

Status changed to In Progress by agent (572b2e24-304b-41a3-b3c8-aff50f2193af)

### 2026-12-20T22:51:32.236Z · agent · agent (572b2e24-304b-41a3-b3c8-aff50f2193af)

TA6586 routed on 4 layers (commit 0902996): DRC 0 errors, parity 0, 1 unrouted (U17.7 GND; needs U17 moved ~0.5 mm or +5V trunk rerouted). Motor outputs 2.6 mm; stall current is an assumption. Open: R10.1 DRC oddity, INA pair long (R5/R6/C38 placement), buck 1 oz vs datasheet 2 oz. See PCB/reports/review/2026-12-20-rev21-ta6586-routing.md.

### 2026-12-21T00:29:04.366Z · system · agent (572b2e24-304b-41a3-b3c8-aff50f2193af)

Status changed to Done by agent (572b2e24-304b-41a3-b3c8-aff50f2193af)

### 2026-12-21T00:29:04.713Z · agent · agent (572b2e24-304b-41a3-b3c8-aff50f2193af)

Routed, DRC 0 errors/0 unrouted/parity 0. Review: PCB/reports/review/2026-12-21-*.md. Open: PCB/fab/MORNING_CHECKLIST.md
