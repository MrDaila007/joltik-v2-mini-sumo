# Task for the browser agent: price comparison, Joltik V2 Rev 2.1 (read-only, no purchase)

You drive a logged-in browser. Goal: find the cheapest way to get 5 copies of each of two PCB variants (TA6586 and DRV8874) with SMD assembly on 2 copies of each, and report prices. **Never click Pay, Place Order, Submit Order or add a payment method. Stop at the quote page. Do not change account settings. Do not enter personal data other than selecting a shipping country already preselected.** Report every price line exactly as shown, with the screenshot or text; mark anything you could not read as unknown. Do not guess prices.

## Files (in `PCB/fab/quote/` and `PCB/fab/quote_split/`)
- Scenario A, one panel with both boards: `MiniSumo_panel_gerber_drill.zip` (80.02 x 88.10 mm, 2 different boards, tabs with 0.5 mm bites, 5 mm rails top/bottom), BOM `panel_JLCPCB_BOM_SMD.csv`, CPL `panel_JLCPCB_CPL_SMD.csv`.
- Scenario B, two separate boards (no panel): `quote_split/MiniSumo_TA6586_quote.zip` and `MiniSumo_DRV8874_quote.zip` (each with Gerber zip, BOM, CPL). If these do not exist yet, say so and skip B.

## PCB parameters (all scenarios)
4 layers, FR-4 TG135, 1.6 mm, outer 1 oz / inner 0.5 oz, white solder mask, black silkscreen, LeadFree HASL, min via 0.3 mm, qty 5 (panels in A, boards in B). Via covering: record the price for `Plugged`, `Epoxy Filled & Capped`, and note `Copper paste` as too expensive (already 337 USD in A). Remove order number: "Remove Mark".

## What to read at JLCPCB (jlcpcb.com, USD, shipping country as preselected)
A. Panel by Customer (Column 1, Row 2; try Different Design 1 and 2), then also try Delivery Format = Single PCB with the same file. Record the full Charge Details for each, and whether the site shows an error or warning. Known so far (owner screenshots, 22 Dec): Panel by Customer, white, LeadFree HASL, Plugged = 43.51 USD (engineering fee 25.00, finish 5.20, colour 5.00, board 4.90, via plating 3.41); Epoxy adds about 21; Single PCB default 13.00 (green/white).
B. Each board separately: Delivery Format Single PCB, qty 5 each (ask the site whether "Different Design 2" is cheaper than two orders); then the same with "Panel by JLCPCB" (2 x 1 or similar) and record the panelization fee.
C. Assembly (PCBA): Standard vs Economic (Economic was greyed out for the panel: record why if shown), Both Sides, PCBA qty 2, Edge Rails "Added by Customer" for A and as the site demands for B, Parts Selection "By Customer", Confirm Placement No. Upload BOM and CPL with "Complete File, just proceed with my own files" (A) or as the site requires (B). Record per scenario: component cost, feeder loading fee, SMT assembly fee, stencil fee, setup/engineering fee, hand-soldering/manual fees, total, number of Basic and Extended part types, any unavailable parts or warnings (hover the orange icon next to the KEY switches C49234124 and report the text).
D. For A and B, give the grand total: PCB + assembly + parts + shipping (DHL as shown) for the same deliverable: 5 boards of each variant, 2 of each assembled. Also try PCBA qty 2 vs the minimum and say what the site allows.

## Other fabricators (only if the site gives an instant quote without registration beyond what is already logged in)
PCBWay (pcbway.com) and Elecrow (elecrow.com): same PCB parameters; record bare-board price for scenario A and B, whether "different design in panel" or two designs is supported, and whether SMD-only assembly (through-hole parts left empty) is allowed. If a quote needs an account or an email to a salesperson, stop and report that.

## Output
Write a table: scenario, fabricator, PCB price, assembly price, parts price, shipping, total, notes/warnings, plus a one-paragraph conclusion on what is cheapest and by how much. List what you could not read. Do not recommend anything outside the numbers you saw.
