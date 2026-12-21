# Joltik V2 Rev 2.1: fabricator price comparison (22 Dec 2026, read-only)

Read from the sites' instant-quote pages on 22 Dec 2026, about 00:20 to 00:40 CET. Nothing was added to a cart or ordered. All prices are USD as shown on the site. "unknown" means the site did not show the number.

Deliverable: 5 boards of each variant (TA6586, DRV8874), 2 of each assembled (SMD, both sides).
Common PCB settings: 4 layers, FR-4, 1.6 mm, outer 1 oz / inner 0.5 oz, white mask, black silk, LeadFree HASL, min via 0.3 mm, qty 5.

## JLCPCB (signed in, shipping country Poland as preselected, DHL Express)

### Bare PCB
| Case | Settings | Charge details | Price |
|---|---|---|---|
| A, Panel by Customer, Col 1 Row 2, Different Design 1, Plugged | 5 panels 80.02 x 88.1 | Engineering 25.00, Surface finish 5.20, Color 5.00, Board 4.40 | **39.60** |
| A, same, Epoxy Filled & Capped | site forces Horizontal Electroless Copper Plating | + Via covering 17.41, Via plating 3.40 | 60.41 |
| A, same, Copper paste Filled & Capped | site forces Confirm Production file = Yes | Via covering 336.65, Via plating 3.40, Confirm file 1.05 | 380.70 |
| A, Panel by Customer, Different Design 2 | site removes the Column/Row field and greys out Single PCB and Panel by JLCPCB | + Panel 16.54 | 56.14 |
| A, Delivery Format Single PCB (same panel file) | no error or warning shown on the form | Special Offer 8.00, Surface finish 5.20, Color 5.00 | **18.20** |
| A, Single PCB, Epoxy | | Via covering 17.41, Via plating 3.40 | 39.01 |
| B, TA6586, Single PCB | 80.02 x 38.05 | Special Offer 8.00, Surface finish 5.10, Color 5.00 | **18.10** |
| B, TA6586, Single PCB, Epoxy | | Via covering 16.92, Via plating 3.35 | 38.37 |
| B, DRV8874, Single PCB | 80.02 x 38.05 | same lines as TA6586 | **18.10** |
| B, TA6586 file, Different Design 2 | site switches to Panel by Customer | Engineering 25.00, Panel 16.54, Surface finish 5.10, Color 5.00, Board 1.90 | 53.54 |
| B, TA6586, Panel by JLCPCB, default (1 x 1, no rails) | | Engineering 25.00, Surface finish 5.10, Color 5.00, Board 1.90 | 37.00 |
| B, TA6586, Panel by JLCPCB, 1 col x 2 rows, V-cut, 5 mm rails top/bottom, 5 panels (= 10 copies of one board) | panel 80.02 x 86.1 | Engineering 25.00, Surface finish 5.20, Color 5.00, Board 4.30. No separate panelization line | 39.50 |

On the PCB page with PCBA off: shipping estimate DHL Express 22.23, 2-4 business days, 0.24 kg (A) / 0.18 kg (B).

### Assembly (Standard PCBA, both sides, PCBA qty 2, By Customer parts, Confirm Parts Placement No)
- Economic is greyed out on all three quotes. Hover text: "The PCB specs you chose are not supported for Economic PCBA."
- PCBA qty: the site allows 2 to 5 (custom qty field).
- A: Edge Rails "Added by Customer", BOM/CPL as "Complete File, just proceed with my own files".
- B: Edge rails default "Added by JLCPCB". Site text: "The board size is modified to be 80.02mm*70.05mm due to adding two 5mm edge rails on the shorter sides." No file-format choice for a single board.
- KEY switches C49234124 (KEY1/KEY3 and KEY101/KEY103): qty 0, unticked. Orange icon text: "Multiple lines in the BOM have been matched to the same part. Please check if the matching is correct." "Do not place" was chosen at the "Project has unselected parts" prompt.

| Line | A panel | B TA6586 | B DRV8874 |
|---|---|---|---|
| BOM lines detected / confirmed | 28 / 28 | 23 / 23 | 24 / 24 |
| Basic part types (my count from the table) | 13 | 11 | 12 |
| Extended part types (incl. KEY, which is not placed) | 13 | 11 | 11 |
| PCB price | 39.60 (Board shown 4.40 here, 4.90 with PCBA on the quote page) | 18.20 | 18.20 |
| Setup fee | 51.50 | 51.50 | 51.50 |
| Stencil | 16.54 | 16.54 | 16.54 |
| Panel / Large size | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| Components | 22.92 (25 items) | 13.63 (21 items) | 12.42 (22 items) |
| Feeders loading fee | 38.75 | 32.55 | 34.10 |
| SMT assembly | 1.99 | 1.34 | 1.33 |
| Packaging fee | 0.50 | 0.50 | 0.50 |
| Hand-soldering / manual assembly | no line shown on summary (dash on the quote page) | same | same |
| Standard PCBA price | 132.20 | 116.06 | 116.39 |
| **Total (PCB + PCBA)** | **171.80** | **134.26** | **134.59** |
| Weight | 615.30 g | 497.70 g | 497.70 g |
| Shipping | unknown (not shown on the PCBA summary) | unknown | unknown |

## PCBWay (not signed in, instant form without Gerber upload; shipping country preselected United States)
- 4 layers: FR4-TG locked to S1000H TG150 (TG130-140 not selectable). Inner copper options start at 1 oz (no 0.5 oz). Via: "Plugged vias with solder mask". Remove product No: "Yes (extra+$1.5)".
- A: Panel by Customer, 2 different designs, X-out Not Accept, 80.02 x 88.1, 5 sets: PCB **130.65**, DHL 26.55 (0.12 kg), total 157.20.
- B: Single pieces, 1 design, 80.02 x 38.05, 5 pcs: PCB **58.45**, DHL 26.55, total 85.00 (one board).
- B: Single pieces, "Different design in panel" 2, 80.02 x 38.05, 5 pcs: PCB 83.87, DHL 26.55, total 110.42.
- Assembly (tried on the B 2-design config): Turnkey, both sides, qty 2, other parameters left blank. Assembly 29.00, struck-through price 142.00. Shipping 28.95 with "Order discount -28.95". Total 112.87. Site text: "Price does not include PCB fabrication or the cost of components, exact quotation will be updated after all the files you uploaded pass review". Components: unknown. SMD-only (THT left empty): not stated on the form; there is a free-text "Detailed information of assembly" field.

## Elecrow (not signed in, instant form; shipping country preselected United States)
- The form has no via covering, inner copper, TG, or order-number options.
- A: 4 layers, 80.02 x 88.1, 2 designs, white, HASL Lead Free, 1 oz, qty 5: **67.90**, ShenZhenDHL (2-5 business days) 30.29.
- B: 80.02 x 38.05, 1 design: **44.90** per board. 2 designs at this size: 67.90.
- Assembly: not quoted (separate PCB Assembly page, not opened).

## Summary table (USD)
| Scenario | Fabricator | PCB | Assembly | Parts | Shipping | Total | Notes |
|---|---|---|---|---|---|---|---|
| A panel | JLCPCB | 39.60 | 109.28 (PCBA 132.20 minus parts) | 22.92 | unknown | 171.80 + shipping | KEY not placed; Economic not available |
| A panel, Single PCB format | JLCPCB | 18.20 | not quoted | not quoted | unknown | unknown | site showed no warning; "Additional charges may apply for special cases" |
| B two orders | JLCPCB | 18.20 + 18.20 | 102.43 + 103.97 | 13.63 + 12.42 | unknown | 268.85 + shipping | setup and stencil paid twice |
| A panel | PCBWay | 130.65 | not quoted for A | unknown | 26.55 (to USA) | 157.20 bare | TG150 and 1 oz inner forced |
| B | PCBWay | 83.87 (2 designs) or 2 x 58.45 | 29.00 promo (B config) | unknown | 0 after discount | 112.87 without parts | "subject to our review" |
| A panel | Elecrow | 67.90 | not quoted | not quoted | 30.29 (to USA) | 98.19 bare | missing via/inner copper options |
| B | Elecrow | 67.90 (2 designs) or 2 x 44.90 | not quoted | not quoted | 30.29 (to USA) | 98.19 bare (2 designs) | |

## Conclusion (numbers seen only)
For the full deliverable with assembly, the only complete quotes are JLCPCB's. Scenario A (one panel) costs 171.80 and scenario B (two separate assembled boards) costs 268.85, both before shipping. A is 97.05 cheaper, mostly because B pays the 51.50 setup fee and the 16.54 stencil twice. For bare boards, JLCPCB is the lowest seen. A Panel by Customer costs 39.60, and the same file as Single PCB costs 18.20. B is 2 x 18.10. Elecrow is 67.90 for either A or B with 2 designs, and PCBWay is 130.65 for A or 83.87 for B with 2 designs. PCBWay and Elecrow shipping was quoted to the United States, not Poland, so their shipping is not comparable.

## Could not read / not done
- JLCPCB shipping for the PCBA orders (not shown before the cart). The PCB-only estimate was 22.23 at 0.24 kg.
- JLCPCB assembly with the panel file as Delivery Format = Single PCB.
- JLCPCB whether two B orders ship together in one parcel.
- PCBWay assembly for A, component cost, and SMD-only policy; PCBWay prices for Poland.
- Elecrow assembly, and Elecrow prices for Poland.
- JLCPCB had already ticked the box "I agree to the Terms and Conditions of JLCPCB assembly Service" on the quote form; it was not clicked during this session.
