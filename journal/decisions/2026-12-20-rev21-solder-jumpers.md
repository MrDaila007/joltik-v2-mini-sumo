---
date: 2026-12-20
type: decision
area: pcb
status: accepted
tags:
  - decision
---

# Rev 2.1 hand-soldered jumpers

## Decision

Use compact 0805-size SMD solder jumpers on both Rev 2.1 motor-driver alternatives. The owner will bridge the exposed pads by hand with a drop of solder.

- JP1 has three pads. Pad 1 is 3.3 V, pad 2 is FC_VSEL, and pad 3 is 5 V. Bridge 1–2 for 3.3 V or 2–3 for 5 V. Only one pair can be bridged at a time.
- JP2 has two pads. A solder bridge connects the onboard 5 V rail to MCU_5V. Removing the solder bridge isolates those two nets.

## Consequences

Replace the existing pin-header footprints on both variants during the Rev 2.1 schematic and placement update. The footprints need exposed pads with a gap for hand soldering. Exact pad geometry and fit are pending.

## Links

- Daily: [[daily/2026-12-20]]
- [Rev 2.1 projects](../../PCB/boards/revisions/2.1/README.md)
