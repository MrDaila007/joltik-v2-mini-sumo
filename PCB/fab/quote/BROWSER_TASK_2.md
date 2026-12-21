# Browser task 2: JLCPCB follow-up (read-only, no purchase)

Same rules as `BROWSER_TASK.md`: never click Pay, Place Order, Submit Order, add payment, or change account settings. Stop at the quote/cart page. Record every price line exactly as shown; mark unreadable items unknown. Do not guess. Panel parameters are unchanged (Panel by Customer, 4 layers, TG135, 1.6 mm, 1 oz outer / 0.5 oz inner, white mask, black silk, LeadFree HASL, Plugged, Remove Mark, qty 5 panels, PCBA qty 2, Standard, Parts Selection By Customer, Edge Rails Added by Customer). Use the same shipping country as the first run (Poland) for every JLCPCB quote.

Files (in `PCB/fab/quote/`): `MiniSumo_panel_gerber_drill.zip`, `panel_JLCPCB_BOM_SMD.csv` (NEW: KEY switches merged into one line, 27 lines), `panel_JLCPCB_CPL_SMD.csv` (NEW rotation of electrolytic caps), and for step 3 `panel_JLCPCB_BOM_TOPONLY.csv` (19 lines) + `panel_JLCPCB_CPL_TOPONLY.csv` (51 parts, top side only).

## 1. Re-quote the panel with the fixed BOM/CPL, Both Sides
1. Upload the Gerber, enable assembly, Both Sides, upload the new BOM and CPL.
2. Report: number of BOM lines detected, whether the KEY row (C49234124) still shows a warning icon (quote its tooltip text) and its quantity, any other warnings, stock shortages or "unavailable" parts.
3. Report all assembly price lines: components, Basic/Extended count, feeder/loading fee, setup fee, stencil fee, SMT fee, any other line, PCB price, and the page total. If shipping appears at any step, record it.

## 2. Placement preview (needed to check rotation)
Open the placement/component preview. For each of these take a screenshot or describe in words the orientation relative to the pad and the pin-1 / polarity mark, top and bottom views separately:
- Electrolytic capacitors C11, C13, C111, C113 (top): is the dark negative stripe / "−" on the GND side (the pad towards the board centre-left is GND on our footprint: report which pad side the stripe is on and which pad has the "+" mark)?
- D101 (SMB diode, bottom): cathode stripe against our K pad.
- U17 (TSSOP-14), U18 (TSOT-23-6), U19 (VSSOP-10), U24 (SOT-23-5), and one of U16/U20-U23 (SOT-23-5 bottom): is the pin-1 marker of the model on our pin-1 pad? List which ones look wrong.
- L1, L101 (inductors) and the KEY switches: any visible rotation problem.

## 3. Top-only assembly price
Same panel Gerber. Set assembly side to **Top Side only** (not Both Sides). Upload `panel_JLCPCB_BOM_TOPONLY.csv` and `panel_JLCPCB_CPL_TOPONLY.csv`. Report all price lines as in step 1, and the difference to Both Sides. Also report whether Economic becomes selectable with Top only; if still greyed, quote the reason text. If Economic becomes available, report its full price lines too (do not choose parts outside our BOM).

## 4. Hand-soldering and extras
- Is there any option to have JLCPCB hand-solder through-hole parts or the DRV8874PWPR (C-code: our file has none, they are out of stock)? Report the offered services and prices only.
- Report the price lines for the "Plugged" via covering vs "Epoxy Filled & Capped" again on the panel (to confirm +20.81).
- Report the shipping cost and options (DHL etc.) for the full assembled order as shown in the cart/checkout summary, without proceeding to payment. If a shipping address is required to see it, stop and report that instead of entering one.

## Output
A table: step, setting, PCB, assembly lines, parts, shipping, total, warnings. Then three short answers: (a) does the KEY warning disappear and is the part orderable, (b) which components in the preview look rotated/polarised wrong, (c) how much cheaper Top-only is than Both Sides.
