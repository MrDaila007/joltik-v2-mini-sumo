# Rev 2.2: panel rail fix and re-export (2026-12-22)

DRAFT export, not a production release. Not independently reviewed. Nothing ordered, nothing committed. Board and schematic files were not edited.

## Panel change

- Bug (B1 of the power switch verification): the rails touched the boards and `panel_fix_outline.py` then removed the shared 74 mm edges, so both outer board edges were fused to the rails.
- `scripts/panelize.py`: rails one gap away from the boards; two 5 mm tabs (centres x 16 and 54 mm, clear of SW1 at x 64-80) on every board edge; 0.5 mm NPTH mouse bites at 1.0 mm pitch on the board side of each tab (48 holes).
- `scripts/panel_fix_outline.py` is no longer needed and was moved to Trash.
- Gap is 4 mm, not 2 mm. With 2 mm the DRC had 3 errors: the SW1 courtyard (knob, about 3.6 mm past the edge) overlapped START_MODULE_2, a mounting hole of the second board and a rail tooling hole.
- Panel 80.02 x 98.10 mm (was 88.10), under 100 x 100. Tooling holes and fiducials stay on the rails.
- Fit SW1 after depanelling. No tab or cut is near the knob.

| Before | After |
| --- | --- |
| ![before](img/2026-12-22-panel-edge-before.png) | ![after](img/2026-12-22-panel-edge-after.png) |

The plotted `Edge_Cuts` Gerber was also rendered and inspected: every board edge is a closed cut except at the tabs.

## Rev 2.1 panel (tag `rev2.1-order`)

**It has the same bug**, both in `PCB/panel/MiniSumo_panel.kicad_pcb` at the tag and in the panel Gerber zip inside `fab/MiniSumo_Rev21_quote_package.zip`: no cut between x 3 and 77 mm at either rail ([render](img/2026-12-22-panel-edge-rev21.png)). If that panel was ordered, the rails have to be sawn or routed off. `main` and the tag were not changed.

## DRC, counts, hashes

Full tables and SHA-256 are in `fab/README.md`, Rev 2.2 section. DRC errors 0, unconnected 0, parity 0 (panel 78 warnings, TA6586 24, DRV8874 22; cosmetic or library). `check_assembly.py` passes.

| | Panel | TA6586 | DRV8874 |
| --- | ---: | ---: | ---: |
| Placed by JLCPCB (top) | 59 | 29 | 30 |
| Hand: bottom SMD | 53 | 26 | 27 |
| Hand: top SMD | 6 | 2 | 4 |
| Hand: THT, modules, wires | 24 | 13 | 11 |
| DNP | 6 | 3 | 3 |

SW1 (THT) and Q2, R31-R33, C40, C41 (bottom) are in the hand lists only.

## Other output changes

- Bottom assembly drawings: the switch parts are shown enlarged below the board with reference and value.
- Checklists: warning that R31 470k and R32 47k must not be swapped, plus Kapton and solder order.
- Purchase list: SW1 bought locally; AO4447A C125867; the 1k reel (C21190) is no longer counted twice.
- `quote/BROWSER_TASK_3.md`: new panel size; file names unchanged.
- `docs/fabrication-rules.md`: panel description updated.
