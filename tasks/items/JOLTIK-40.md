---
key: JOLTIK-40
title: Select and verify the onboard 5 V regulator
status: in_progress
priority: none
due_date: 
parent_key: 
labels: PCB
updated_at: 2026-12-20T15:04:56.064Z
---

# JOLTIK-40: Select and verify the onboard 5 V regulator

- Status: `in_progress`
- Priority: `none`
- Labels: PCB
- Parent: (none)
- Due: (none)

## Description

Confirm the logic and sensor load budget, 2S minimum loaded voltage, maximum 3S LiHV voltage and switching transients, and component fit.

## Sources

- [PCB/HANDOFF.md](<PCB/HANDOFF.md>)
- [journal/decisions/2026-12-20-rev21-battery-only-power.md](<journal/decisions/2026-12-20-rev21-battery-only-power.md>)

## Subtasks

(none)

## Comments

### 2026-12-20T15:04:56.068Z · system · Tasks

Status changed to In Progress · dispatched to Codex · High (Worktree)

### 2026-12-20T15:04:56.068Z · system · Tasks

Dispatched to Codex · High (Worktree)

### 2026-12-20T15:04:59.429Z · system · Tasks

Thread "JOLTIK-40 · Select and verify the onboard 5 V regulator" failed · 22c3ef09-3790-42e9-b6b9-53c2cdc0f146

### 2026-12-20T15:08:19.784Z · agent · agent (22c3ef09-3790-42e9-b6b9-53c2cdc0f146)

Read the accepted Rev 2.1 baseline for both variants. The 3S LiHV full-charge calculation is 13.05 V at 4.35 V/cell. I am comparing three stocked 2 A buck candidates against the loaded 2S floor, input transient limits, and full converter footprint. Pack sag and braking peaks remain bench inputs.

### 2026-12-20T15:10:11.235Z · agent · agent (22c3ef09-3790-42e9-b6b9-53c2cdc0f146)

Bench candidate: Diodes AP63205WU-7, with TI LMR51420XDDCR and TPS62932DRLR as alternatives. The provisional rail allocation is 535 mA, with a 0.75 A continuous and 1 A transient design target. KiCad 10.0.9 read-only checks identified a common 10 × 10 mm rear-board pocket after J3/J4 removal. Chassis height, bulk/clamp and USB isolation fit remain open. The TA6586 datasheet allows 14 V operating and 15 V absolute, so the shared rail has only 0.95 V operating headroom at 3S full charge.

### 2026-12-20T15:10:11.644Z · system · Tasks

Thread "JOLTIK-40 · Select and verify the onboard 5 V regulator" failed · 22c3ef09-3790-42e9-b6b9-53c2cdc0f146

### 2026-12-20T15:17:45.048Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Verified JLCPCB catalog data via `pcbparts` (2026-12-20T12:02:37Z) and saved `PCB/reports/review/rev21-5v-regulator-review.md` in main checkout. Primary candidate: `AP63205WU-7` (`C2071056`, fixed 5 V, 3.8–32 V, 2 A, 1.1 MHz SS, 18,880 stock, $0.4608). Alternates: `LMR51420XDDCR` (`C5246146`, 36 V, 150 °C TJ, $0.7376) and `TPS62932DRLR` (`C3032935`, SOT-583, 12 µA Iq, $0.7473). Waiting on owner IC choice + measured load budget.

### 2026-12-20T15:20:56.001Z · system · Tasks

No activity for 10 minutes: nudged the agent once. If nothing moves, this task goes to Needs you as Stopped.

### 2026-12-20T15:20:57.467Z · system · Tasks

Thread "JOLTIK-40 · Select and verify the onboard 5 V regulator" failed · 22c3ef09-3790-42e9-b6b9-53c2cdc0f146

### 2026-12-20T15:27:09.519Z · agent · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Owner delegated regulator choice. Selected onboard `AP63205WU-7` (`C2071056`) over Matek MBEC2A because documented MBEC2A input min is 7 V (drops out under loaded 2S sag), while AP63205WU-7 covers 3.8–32 V, fixed 5 V, 2 A, 1.1 MHz SS, 18,880 stock ($0.4608). Backup: `LMR51420XDDCR` (`C5246146`). Next: pick exact passive MPNs and save Diodes DS41326 locally.

### 2026-12-20T16:21:11.345Z · system · Tasks

Thread "JOLTIK-40 · Select and verify the onboard 5 V regulator" completed — final message posted · 22c3ef09-3790-42e9-b6b9-53c2cdc0f146
