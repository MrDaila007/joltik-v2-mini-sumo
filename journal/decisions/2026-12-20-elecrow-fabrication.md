---
date: 2026-12-20
type: decision
area: pcb
status: accepted
tags:
  - decision
  - pcb
  - fabrication
---

# Fabricate Rev 2.1 at Elecrow

## Context

The owner will order the boards from [Elecrow](https://www.elecrow.com/). Source: Elecrow "Regular Custom PCB" specification, saved as [Elecrow-PCB-Specification-FAQ.pdf](../../PCB/docs/datasheets/Elecrow-PCB-Specification-FAQ.pdf). Values below are quoted from that PDF. Re-check them on the live order page before ordering.

## Decision

Use these as the design rules for the 4-layer Rev 2.1 boards (regular service, FR-4 TG130, 1 oz outer / 0.5 oz inner copper):

| Rule | Elecrow minimum |
| --- | --- |
| Trace width and spacing | 0.15 mm (1 oz), 0.25 mm (2 oz) |
| Pad spacing, trace to pad | 0.15 mm |
| Via / through hole | 0.25 mm via, 0.3 mm through hole (as printed; unclear if drill or pad) |
| Annular ring, 4 layers | 0.2 mm |
| Hole to hole spacing | 0.35 mm |
| Outline to trace | 0.7 mm (0.6–1.6 mm board) |
| Silkscreen | height 0.8 mm, line width 0.15 mm, spacing 0.15 mm |
| IC solder mask dam | 0.25 mm |
| Outline tolerance | ±0.2 mm |
| Finish | HASL, HASL lead free, immersion gold |
| Stackup | 4-layer: 7628 prepreg 0.17–0.19 mm, 2116 0.10–0.12 mm; no custom stackup (premium only); no blind/buried vias |
| Files | RS-274-X Gerber, zip/rar up to 30 MB; name inner layers Inner1/Inner2 and add a stackup comment |

## Consequences

- Set KiCad design rules and net classes to these minimums (plus margin) before routing.
- INA237 `VSSOP-10` pads are 0.3 mm wide at 0.5 mm pitch, so the gap is 0.2 mm. That is below the 0.25 mm mask dam. Expect Elecrow to merge those mask openings. Solder bridge risk is unverified; check at CAM review or loosen with an owner-approved alternative.
- The current DRC has 7 `text_height` warnings. Elecrow needs 0.8 mm text height, so fix silkscreen before ordering.
- Assembly is separate: Elecrow PCBA takes a BOM in CSV/XLS/XLSX from their template plus a pick-and-place file, and sources parts itself or takes consigned parts. Not yet checked against our BOM.
- No impedance control and no published via/pad table were found. None is needed for these boards.

## Alternatives considered

Premium service (3 mil, custom stackup) is possible by email quote but is not needed for these rules.

## Links

- [[decisions/2026-12-20-rev21-footprint-resolution]]
- [Handoff](../../PCB/HANDOFF.md)

## Applied to KiCad projects (2026-12-20)

Both `.kicad_pro` now use: clearance and track min 0.15 mm, annular ring 0.2, hole-to-hole 0.35, text height 0.8 and thickness 0.15, copper-to-edge 0.7. Net classes: `Default` 0.2 mm track; `Power` 0.8 mm track, 0.8/0.4 via, for the battery, buck, 5 V and motor nets. The 0.8 mm width is a first estimate to check with `pcb-current-check` once copper exists, not a verified current rating.

Result: DRC parity 0 on both. New error on both boards: U13 pad 1 (TX) is 0.6585 mm from the outline, below the 0.7 mm rule. It comes from the RP2040-Zero footprint position, which the placement left unchanged. Owner decides: move U13 or accept with Elecrow confirmation. Mask dam below 0.25 mm at U19 and U6/U7 is not covered by a KiCad rule here and still needs the Elecrow answer.

## Colours

Order white solder mask with black silkscreen (owner choice, 2026-12-20). Elecrow's regular service does not let the customer pick the silkscreen colour (PDF table: "Not allowed to specify"), so black silk on white mask is the factory result. Unverified: whether white mask changes the 0.25 mm dam or the narrowed 0.24 mm openings on U19 and U6/U7 (white mask is sometimes less precise). Include this in the question to Elecrow. Silkscreen contrast is good, but dark copper-free areas show the black logo only where it sits on mask.

## Fabricators, panel and assembly scope (2026-12-20)

- **Candidates:** Elecrow, JLCPCB, and PCBWay (PCBWay rules not yet read). Decide after the Elecrow mask answer and quotes.
- **Panel:** both variants in one panel (`PCB/scripts/panelize.py`, output `PCB/panel/`), so each panel gives one TA6586 and one DRV8874. Draft size 90.02 × 88.10 mm, within the 100 × 100 mm price tier, 5 mm rails, 2 mm gap, mouse-bite tabs, tooling holes and fiducials. DRV8874 references are renumbered (+100) so the assembly BOM/CPL has unique designators. Regenerate after any board change.
- **Assembly:** partial. The factory places the SMD parts that are cheaper to place by machine. The owner hand-solders DIP and other through-hole parts and anything cheaper by hand. One assembled copy of each board is needed.
- **JLCPCB rules read from its capabilities page (not verified on the order form):** track/space 0.09 mm multilayer 1 oz, mask bridge 0.13 mm for white or black mask, silkscreen text height at least 1.0 mm and line at least 0.15 mm, copper to routed edge at least 0.2 mm, V-cut panel at least 70 × 70 mm, edge rails 5 mm recommended for SMT. Our 0.8 mm text would violate the JLCPCB 1.0 mm rule. Silkscreen colour is not listed there, so white mask with black silk is unconfirmed at JLCPCB.
- **Open:** the panel DRC reports one `invalid_outline` (self-intersecting outline) from the tab geometry. Resolve before exporting Gerbers.
