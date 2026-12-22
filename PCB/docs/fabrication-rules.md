# Fabrication rules for all fabricators

20 December 2026. One rule set that satisfies **Elecrow, JLCPCB, and PCBWay** at once, so the same Gerbers can go to any of them. Each value is the strictest of the three published limits. Sources and dates: [fabricator decision note](../../journal/decisions/2026-12-20-elecrow-fabrication.md), [cost comparison](review/rev21-fabrication-cost.md), [Elecrow PDF](datasheets/Elecrow-PCB-Specification-FAQ.pdf). The KiCad projects in `PCB/boards/*/*.kicad_pro` carry these values; change both together.

| Rule | Design value | Limiting fabricator | Notes |
| --- | --- | --- | --- |
| Board | 4 layers, 1.6 mm, 1 oz outer, 0.5 oz inner | all | no custom stackup, no blind or buried vias |
| Track width and clearance | min 0.15 mm, use 0.2 mm by default | Elecrow 0.15 | 2 oz copper would need 0.25 mm |
| Via | 0.7 mm pad, 0.3 mm drill | Elecrow annular ring 0.2 mm | Power class vias 0.8 / 0.4 mm |
| Through-hole annular ring | at least 0.2 mm | Elecrow (4 layers) | |
| Hole to hole | at least 0.45 mm | JLCPCB pad holes 0.45 | Elecrow 0.35, PCBWay not stated |
| Copper to board edge | at least 0.7 mm | Elecrow | JLCPCB 0.2, PCBWay 0.25 |
| Mask bridge between IC pads | at least 0.25 mm | Elecrow | JLCPCB 0.13 and PCBWay 0.1 for white mask. Negative mask margin on fine-pitch ICs gives 0.26 mm |
| Silkscreen text | at least 1.0 mm high, 0.15 mm thick | JLCPCB 1.0 mm | Elecrow and PCBWay 0.8 mm |
| Silkscreen line | at least 0.15 mm | all | pad to silk 0.15 mm (JLCPCB) |
| Mask and silk colour | Rev 2.2: green mask, white silkscreen (JLCPCB Economic assembly needs green on 4 layers; owner decision 2026-12-22). Rev 2.1: white mask, black silk | | Economic availability with green confirmed on the live JLCPCB quote 2026-12-22 |
| Outline tolerance | assume ±0.2 mm | Elecrow, JLCPCB | |
| Finish | HASL lead-free (chosen by the owner 2026-12-21; ENIG is the alternative) | all | decided |
| Files | RS-274X Gerber, Excellon drill, zip | all | Elecrow max 30 MB; inner layers named Inner1 / Inner2 |

## Panel

Both variants in one panel ([`panelize.py`](../scripts/panelize.py)): 5 mm rails, 4 mm gap between boards and between each board and rail (the SW1 knob overhangs the edge), two 5 mm tabs per edge with mouse bites of 0.5 mm NPTH holes at 1.0 mm pitch (48 holes), 2 mm tooling holes, 1 mm fiducials, at most 100 × 100 mm. Limits behind it: JLCPCB 5 mm tooling edge, 2 mm tooling, 1 mm fiducials; tab routing gap at least 1.6 mm, tab at least 4 mm (JLCPCB); PCBWay stamp holes at least 0.45 mm, 2 mm tabs. Assembly files need unique designators, so DRV8874 references are renumbered +100 in the panel.

## Assembly

Partial assembly: SMD placed by the factory, through-hole parts hand-soldered by the owner. BOM as CSV/XLS with MPN and a pick-and-place file (all three). Whether SMD-only assembly is accepted is unconfirmed at every fabricator.

## Unverified

Elecrow mask acceptance at the narrowed 0.24 mm pad openings, white-mask behaviour at fine pitch, JLCPCB silkscreen colours, and all prices. Check these on the live order forms before paying.
