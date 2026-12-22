# Browser task 3: JLCPCB quote for Rev 2.2 (read-only, never pay or order)

You drive the owner's browser; the owner has already signed in to JLCPCB.

## Hard rules
- Never click Pay, Place Order, Submit Order or Checkout/Secure Checkout, never add or use a payment method, do not change account settings, do not enter or edit an address or personal data.
- The cart is the last page. If Save to Cart asks for anything not described here (for example a customs "Product Description"), stop there and report it.
- Coupons: only look and read. Do not buy, redeem or claim anything, and do not apply a coupon if applying it opens a payment step.
- Record every price line exactly as shown. Unreadable or not shown = "unknown". Do not guess.
- Do not replace, add or remove parts. If a part is short or unavailable, record it and leave it.

## Common settings
4 layers, FR-4 TG135, 1.6 mm, outer 1 oz / inner 0.5 oz, **green** mask, white silkscreen, LeadFree HASL, via covering Plugged, Remove Mark, PCB qty 5. PCBA: **Economic**, **Top Side only**, PCBA qty 2, parts By Customer, Confirm Parts Placement as preselected (record it). Shipping country as preselected.

Files are in `PCB/fab/` (also packed in `MiniSumo_Rev22_quote_package.zip`).

## Quote A: panel (one order)
`quote/MiniSumo_panel_gerber_drill.zip` (80.02 x 98.10 mm), Panel by Customer, **Different Design 2**, tooling holes "Added by Customer" (the panel has its own holes and fiducials). BOM `quote/panel_JLCPCB_BOM_SMD.csv` (18 lines), CPL `quote/panel_JLCPCB_CPL_SMD.csv` (59 parts). Also record whether Economic is selectable with Different Design 2; if not, quote the reason text and give the Standard top-only price.

## Quote B: two separate boards (two orders)
For TA6586 and for DRV8874: `quote_split/<B>/MiniSumo_<B>_gerber_drill.zip` (80.02 x 38.05 mm), Single PCB, BOM `quote_split/<B>/assembly/<B>_JLCPCB_BOM_SMD.csv` (16 lines each), CPL `..._JLCPCB_CPL_SMD.csv` (TA6586 29 parts, DRV8874 30 parts). Record what the site says about tooling holes, edge rails or a size change, and any price for them.

## Quote C: TA6586 only
The TA6586 half of quote B as a single order. Just report its total.

## For every quote record
PCB price lines; PCBA setup, stencil, components, extended-part fee, SMT, nitrogen or any other line; BOM lines detected / confirmed; Basic / Extended count; every warning, shortage or "do not place" (C90755 had low stock); PCBA total; grand total; weight; shipping options and prices if visible before checkout.

## Placement preview (most important)
Parts not placed by design: C11, C13, DRV8874 U6 and U7. For each part below compare the model with the silkscreen pin-1 triangle/mark and pads, and report anything rotated, mirrored or off its pads. Take a screenshot of each doubtful one.
- TA6586: U16, U17, U18, U19, U20, U21, U22, U23, U24, KEY1, KEY3.
- DRV8874: U16, U18, U19, U20, U21, U22, U23, U24, KEY1, KEY3.
- In the panel the DRV8874 references are +100 (U116, U118, KEY101 ...).
- KEY1/KEY3 are a new footprint (XKB TS-1187A, 4 pads): all 4 legs must sit on the 4 pads; a 90 degree turn is an error.
- L1 (two pads, no polarity): only check that it sits on its pads.

For each wrong part give the CPL rotation used and the rotation that would be right.

## Coupons
Look in the account's coupon center for SMT / PCBA / PCB coupons. List each (value, conditions, expiry, which quote it fits) and show each quote total with and without it.

## Output
One table per quote with all price lines, one summary table (A, B total, C: without and with coupons, shipping), and the list of preview problems (or "none seen").
