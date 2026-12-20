---
date: 2026-12-20
type: decision
area: pcb
status: accepted
tags:
  - decision
---

# Rev 2.1 original silkscreen

The fabricated Rev 1 and unbuilt Rev 2 carry a front JOLTIK illustration, a rear JOLTIK HEART illustration and the original author credit. The Rev 2 vectors supplied the artwork for both Rev 2.1 motor-driver layouts. Each side preserves all 32 original polygon fragments at their original size and orientation, translated to fit the new layout. The author credit remains on the back.

The original pin-by-pin labeling style is used on the back. The labels follow the current pad order and functions for the opponent sensor, line sensor and start headers. The center sensor supply is marked SEL, and start header pad 4 is marked NC. The two illustrations and new text were verified against the current KiCad rules.

| Variant | DRC errors | Warnings before | Warnings after | Unconnected |
| --- | ---: | ---: | ---: | ---: |
| TA6586 | 0 | 52 | 45 | 148 |
| DRV8874 | 0 | 47 | 43 | 154 |

All new silk items pass the current DRC without introducing warnings. Source polygons were compared point-for-point after removing the translation. Everything outside the board-level silk edits is byte-identical to the previous PCB files. The artwork still needs a print check against the eventual fabricator's silkscreen capability. Recheck clearance and labeling when the upcoming power and placement edits change the populated board.

- [Fabricated Rev 1](../../PCB/boards/revisions/1/README.md)
- [Rev 2 artwork source](../../PCB/boards/revisions/2/README.md)
- [Rev 2.1 boards](../../PCB/boards/revisions/2.1/README.md)
- Daily: [[daily/2026-12-20]]
