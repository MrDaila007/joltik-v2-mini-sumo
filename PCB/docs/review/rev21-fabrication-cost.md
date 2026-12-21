# Rev 2.1 fabrication cost and fabricator comparison

20 December 2026. Sources are the fabricators' official pages read on this date (see the decision note [Elecrow and fabricators](../../../journal/decisions/2026-12-20-elecrow-fabrication.md)). **Bare-board prices are quote-only at all three fabricators; none is published.** Numbers below marked *derived* are my arithmetic from published rates. Prices change, so re-quote before ordering.

## Order definition (for quotes)

- One panel of both variants, 80.02 × 88.10 mm ([panel script](../../scripts/panelize.py)), 4 layers, 1.6 mm FR-4, white mask, black silkscreen, 1 oz outer. Quantity 5 panels = 5 TA6586 + 5 DRV8874. Finish: HASL lead-free or ENIG (owner choice, not yet made).
- Partial assembly: factory places SMD, owner hand-solders through-hole parts.
- Per panel from the current boards (no DNP, derived from the `.kicad_pcb` files): TA6586 65 SMD parts / 159 pads, 12 through-hole parts / 81 pads; DRV8874 71 SMD parts / 189 pads, 10 through-hole parts / 65 pads. SMD per panel: 136 parts, 348 pads. Through-hole counts include modules and headers (RP2040-Zero, OLED, DIP drivers, connectors).

## Comparison

| Item | Elecrow | JLCPCB | PCBWay |
| --- | --- | --- | --- |
| Bare 4-layer board price | quote only | quote only | quote only |
| Mask bridge | 0.25 mm min | 0.13 mm (white/black) | 0.1 mm (4 mil) green, 4.5 mil black/other |
| Silkscreen text | 0.8 mm height | 1.0 mm height | 0.8 mm height |
| White mask + black silk | yes (silk colour not selectable, black on white) | silk colour not listed | listed (white/black silk offered) |
| Two designs in one panel | not stated | "same stackup, thickness, copper, finish" (blog) | yes, order form has "Different design in panel" |
| Assembly setup | not published | $8.18 economic, $25.56 standard | not published |
| Stencil | $12.00 (widget) | $1.53 economic, $8.21 standard | $15–$45 by size |
| Per-joint SMT | not published | $0.0016 | not published |
| Min assembly qty | 1 pc (summary, unconfirmed) | 2 boards | not stated (dropdown from 5) |
| Leaving THT unassembled | not stated | not stated | not stated |
| Shipping to EU | air mail from $3.18 for 10 g + $0.18 per extra 10 g; DHL via cart | calculator only | calculator only |

## JLCPCB assembly service fee (derived, economic, 5 panels)

| Line | Basis | USD |
| --- | --- | ---: |
| Setup | 8.18 | 8.18 |
| Stencil | 1.53 | 1.53 |
| SMT joints | 348 pads × 5 panels × 0.0016 | 2.78 |
| Feeder loading | 3.07 per extended part type, at least 9 types in the delta BOM; real count not known | at least 27.63 |
| Confirm placement (optional) | 0.45 | 0.45 |
| **Service fee, lower bound** | | **about 40.6** |

This excludes components, bare boards, shipping, duties and VAT. Components: only the delta BOM is priced (about $3.25 per board for the new parts at one-piece prices); the full BOM is not totalled, so the component cost is **unknown**. Extended-part fees will rise with the real count of extended parts.

## Elecrow and PCBWay

- **Elecrow:** stencil $12.00 and optional ICT fixture $300–$1000 are printed; assembly setup and per-part fees are not published. Parts overage rules (summary, unconfirmed): 0603–1206 passives minimum 50 pcs plus 30 extra, 0201/0402 minimum 100 plus 50, so a 1-board prototype order buys many spare passives.
- **PCBWay:** no assembly price list; stencil $15–$45. Sources parts from authorised distributors, so extra cost depends on its quote.

## What I could not compute

Total cost per fabricator needs the quote for bare boards and a priced full BOM. Next steps: (1) export the BOM and position file after routing, (2) get the three quotes with the definition above, (3) ask Elecrow about mask and ask each about partial assembly (SMD only) before choosing. The question to Elecrow is still unsent.
