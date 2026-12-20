---
date: 2026-12-20
type: decision
area: pcb
status: accepted
tags:
  - decision
---

# Rev 2.1 battery-only power

## Context

The saved TA6586 and DRV8874 placements have XT30 for raw battery sensing, J3 for external 6 V, and J4 for external 5 V.

## Decision

The owner requires a single external power connection for normal robot operation. Connect the battery at XT30 for both variants. Feed the motor bridges directly from the battery rail and generate regulated 5 V for logic and sensors on the main PCB. The owner clarified the direct motor feed after the initial discussion of onboard regulators.

## Consequences

Remove external power connectors J3 and J4 and update the motor supply net and test-point labels for raw battery voltage. The sole power converter under this architecture is the logic 5 V regulator. The 2S–3S LiHV range remains a design input for review. Qualify the practical operating range of the battery, bridges and 6 V motors together. The original 3 A estimate was for two motors at 6 V. Recalculate the direct-feed current budget and verify motor pulse current, heating, braking voltage rise, regulator operation under sag, USB isolation, and battery sensing.

## Links

- Daily: [[daily/2026-12-20]]
- [Rev 2.1 projects](../../PCB/boards/revisions/2.1/README.md)
- [PCB handoff](../../PCB/HANDOFF.md)
