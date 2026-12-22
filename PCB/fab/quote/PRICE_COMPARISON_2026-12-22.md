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

## Browser task 2: JLCPCB follow-up (2026-12-22, read-only)

Panel settings as in task 1: Panel by Customer, Col 1 x Row 2, 4 layers, TG135, 1.6 mm, 1 oz / 0.5 oz, white mask, black silk, LeadFree HASL, Plugged, Remove Mark, 5 panels, PCBA qty 2, Standard, parts By Customer, edge rails Added by Customer. USD.

Note: `panel_JLCPCB_CPL_SMD.csv` is dated 00:14. It is the same CPL file as in task 1 and was not regenerated. The BOM and both TOPONLY files are dated 00:43.

| Step | Setting | PCB | Assembly lines | Parts | Shipping | Total | Warnings |
|---|---|---|---|---|---|---|---|
| 1 | Both Sides, new SMD BOM (26 lines) + CPL | 39.60 | Setup 51.50, Stencil 16.54, Panel 0.00, Large Size 0.00, Feeders 40.30, SMT 2.03, Packaging 0.50; PCBA 134.11 | Components (26 items) 23.24; 13 Basic / 13 Extended | not shown (see step 4) | 173.71 | none: 26 detected, 26 confirmed, no warning icons |
| 3 | Top Side, TOPONLY BOM (19 lines) + CPL | 39.60 | Setup 25.75, Stencil 8.27, Panel 0.00, Large Size 0.00, Feeders 29.45, SMT 1.04, Packaging 0.50; PCBA 82.01 | Components (19 items) 17.00; 10 Basic / 9 Extended | not shown | 121.61 | none: 19 detected, 19 confirmed |
| 4 | Plugged vs Epoxy (bare PCB) | 39.60 vs 60.41 | Via Covering +17.41, Via Plating Method +3.40 = +20.81 (confirmed) | – | DHL Express 22.23 estimate (0.24 kg, bare PCB only) | – | – |

Other lines on both quotes: PCB build 3 days 0.00; assembly 3–4 days 0.00 or 2–3 days +49.63. Weight 615.30 g (both sides) and 585.90 g (top only).

- KEY row (C49234124): one line, `KEY1,KEY101,KEY3,KEY103`, qty 13, unit cost 0.3289, Extended, selected. There is no warning icon and no "unselected parts" prompt.
- Economic PCBA stays greyed with Top Side. Tooltip: "The PCB specs you chose are not supported for Economic PCBA, check the available PCB specs for Economic PCBA." The section also states "For Economic PCBA, it only supports single sided placement."
- Hand soldering: the quote shows only "Manual Assembly: Manual placement of parts on the PCB. $0.02 assembly fee per solder joint." and an empty "Hand-soldering labor fee" line. No THT or DRV8874 hand-solder option appears, because those parts are not in the uploaded BOM. No price could be read for them.
- Shipping for the assembled order: unknown. SAVE TO CART first requires a "Product Description" (customs declaration) selection. That choice was not covered by the brief, so I stopped there. Nothing was added to the cart.

### Placement preview (both-sides quote, 2D)

| Part | Side | Seen |
|---|---|---|
| C11, C13, C111, C113 | top | The model's "+" mark and the board's "+" silk are both at the lower pad (toward M1/M2). The dark minus stripe is on the upper pad (toward the RP2040 header). Model and silk agree. |
| D101 | bottom | Model "−" (cathode) at the right end, where the board's double cathode bar is. Agree. |
| U17 TSSOP-14 | bottom | Model pin-1 dot at the corner with the silk triangle (lower left). Agree. |
| U16/U20–U23 SOT-23-5 | bottom | Pin-1 dots on the silk-triangle corner for U20–U23 and U120–U123. Agree. |
| U19/U119 VSSOP-10 | top | Pin-1 dot at the upper-left pin, next to the silk mark. Agree. |
| U24 SOT-23-5 | top | Pin-1 dot at the upper-left pin, under the silk triangle. Agree. |
| **U18/U118 TSOT-23-6** | top | **Mismatch: the silk pin-1 triangle is at the upper-left pad, the model's pin-1 dot is at the upper-right pad, and the model's text is upside down.** Check the CPL rotation (180) and the JLCPCB DFM. |
| L1/L101 | top | The model sits on both pads. Not polarised. |
| KEY1/3/101/103 | top | Bodies centred on the pads. Not polarised. |

### Answers

- (a) Yes. The KEY warning is gone after the merge: one BOM line, qty 13, Extended, selected, no "Do not place". It is orderable in this quote.
- (b) U18 and U118 (AP63205WU, TSOT-23-6) look rotated wrong: the model's pin 1 is not on the silk pin-1 pad. All other checked parts match their silk polarity and pin-1 marks.
- (c) Top-only costs 121.61 against 173.71 for both sides, 52.10 USD less. Setup and stencil are half (25.75 vs 51.50, 8.27 vs 16.54), feeders cost 10.85 less and components 6.24 less. The bottom parts would then have to be soldered by hand.

## Correction (2026-12-22, coordinator)

The panel holds two different designs, so the honest bare-panel price is the "Different Design 2" quote, **56.14 USD**, not 39.60 (Different Design 1) and not 18.20 (Single PCB). The 39.60 and 18.20 lines are kept above as seen on the site but must not be used for ordering. Without factory assembly the cheapest bare-board options are two Single PCB orders (2 x 18.10) or TA6586 only (18.10); see `../selfbuild/order_recipe_JLCPCB.md`.

**U18 follow-up (2026-12-22):** KiCad has U18/U118 at rotation 0 with pads in two vertical columns and pad 1 top-left. With the CPL value 180, the JLCPCB model for C2071056 lies horizontal across those pads (leads up and down), with its pin-1 dot at the top right. That is a 90° error, not 180°. The correct JLCPCB rotation is 270 (KiCad 0 + 270, instead of the KiBot TSOT-23 offset of +180), assuming JLCPCB counts counter-clockwise like KiCad. Confirm this in the preview after regenerating. Details are in `assembly/CPL_rotation_audit.md`.
Fixed: the TSOT-23 offset is now 270 in `make_assembly.py` and `make_assembly_split.py`. Regenerated files: panel JLCPCB CPL (in `assembly/` and `quote/`), `panel_JLCPCB_CPL_TOPONLY.csv` (top rows of the panel CPL), and the TA6586/DRV8874 JLCPCB CPLs. Only the U18/U118 rows changed (180 → 270). Re-checked in the JLCPCB preview with the top-only upload: U18/U118 now sit vertical, with pin 1 on the silk pin-1 pad.

## Economic PCBA with green mask (2026-12-22, read-only)

Same panel quote. Changes: mask Green (the site switched silkscreen to White by itself), PCBA Type Economic, Top Side, PCBA qty 2 (Economic preselects 5), Tooling holes "Added by Customer" (the panel has KiKit tooling holes TO_1..4 and 3 fiducials; Economic preselects "Added by JLCPCB"). TOPONLY BOM and the fixed CPL (U18/U118 at 270): 19 detected, 19 confirmed, no warnings.

- **With white mask, Economic is greyed out. With green mask it becomes selectable.** Under Economic, Both Sides is greyed and Stencil/Fixture Storage "Yes" are greyed.
- PCB 34.60: Engineering 25.00, Via Covering 0.00, Surface Finish 5.20, Board 4.40. The Color line (5.00 for white) is gone.
- Economic PCBA 68.37: Setup 8.24, Stencil 1.55, Panel 0.00, Large Size 0.00, Components (19 items) 28.94, Extended components fee 27.81, SMT Assembly 0.97, Nitrogen reflow soldering 0.86. Assembly 3–4 days 0.00. No 2–3 days option was listed on the summary.
- **Total 102.97.** Standard top-only with white mask: 121.61, so 18.64 less. Weight 644.70 g.
- As shown: components cost 28.94 here against 17.00 in the Standard quote for the same 19 lines, and a Nitrogen reflow line appears although that option is "No" on the form. Reason not shown on the page.
- Not quoted: Standard with green mask. Shipping still not visible before the cart.
- The JLCPCB draft is left in this state (green, Economic, top only).
