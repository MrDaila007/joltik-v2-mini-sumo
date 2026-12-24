# Browser task 4: JLCPCB re-quote of Rev 2.2 after the review fixes (read-only, never pay or order)

You drive the owner's browser; the owner has already signed in to JLCPCB (and LCSC for part 4).

## Why again
Task 3 (results in `JLCPCB_quote_Rev22_2026-12-23.md`) used files that are now stale. Since then (commits a6f86f4, 072657b) the copper changed on both boards (wider battery path, more vias, mounting-hole keep-outs, shorter routes) and some factory-placed parts moved. Upload the NEW files; delete nothing on the site from the old drafts, just start new quotes.

## Hard rules
- Never click Pay, Place Order, Submit Order or Checkout/Secure Checkout, never add or use a payment method, do not change account settings, do not enter or edit an address or personal data.
- The cart is the last page. Do not fill the customs "Product Description"; if Save to Cart requires it, stop there and report.
- Coupons: only look and read. Do not claim, redeem or apply anything.
- Record every price line exactly as shown. Unreadable or not shown = "unknown". Do not guess.
- Do not replace, add or remove parts. Record shortages and leave them.

## Common settings (same as task 3)
4 layers, FR-4 TG135, 1.6 mm, outer 1 oz / inner 0.5 oz, **green** mask, white silkscreen, LeadFree HASL, via covering Plugged, Remove Mark, PCB qty 5. PCBA: **Economic**, **Top Side only**, PCBA qty 2, parts By Customer. Record the preselected Confirm Parts Placement and Nitrogen reflow values and leave them.

Files are in `PCB/fab/`.

## Quote A: panel (one order)
`quote/MiniSumo_panel_gerber_drill.zip` (80.02 x 98.10 mm), Panel by Customer, **Different Design 2**, tooling holes "Added by Customer". BOM `quote/panel_JLCPCB_BOM_SMD.csv` (18 lines), CPL `quote/panel_JLCPCB_CPL_SMD.csv` (59 parts).

## Quote B: two separate boards (two orders)
For TA6586 and for DRV8874: `quote_split/<B>/MiniSumo_<B>_gerber_drill.zip` (80.02 x 38.05 mm), Single PCB, tooling holes as preselected (record). BOM `quote_split/<B>/assembly/<B>_JLCPCB_BOM_SMD.csv` (16 lines each), CPL `..._JLCPCB_CPL_SMD.csv` (TA6586 29 parts, DRV8874 30 parts).

## For every quote record
PCB price lines; PCBA setup, stencil, panel, components, extended-part fee, SMT, nitrogen, any other line; BOM detected / confirmed; Basic / Extended; every warning or shortage; PCBA total; grand total; weight; any shipping estimate shown. Compare each total with task 3 (A 109.07, TA6586 56.06, DRV8874 51.59) and explain any difference you can see in the price lines.

## Placement preview (most important)
1. **Moved parts, check closely and screenshot each:**
   - TA6586: **R1** (moved 38.8 mm, now near x 64.9 / y 16.0 mm on the board, rot 90) and **C36**.
   - DRV8874: **C19** and **C21** (moved and now rot 180) and **C36**.
   - In the panel the DRV8874 references are +100: C119, C121, C136; the TA6586 ones keep their names (R1, C36).
   Each must sit centred on its two pads, not overlapping another part or a via.
2. Quick re-check that nothing else changed: U16-U24 (U116-U124), KEY1/KEY3 (KEY101/KEY103: 4 legs on 4 pads), L1/L101 on its pads, U18/U118 orientation. Report "same as task 3" or the difference.
3. Not placed by design: C11, C13, DRV8874 U6/U7.

## Coupons and shipping (read only)
- Open the details of the **PCBA 20 USD (orders over 100 USD)** coupon: is the 100 USD threshold the whole order or the PCBA part only? Expiry? Does it fit quote A?
- Can one coupon be used per item in the cart, or one per checkout? (Read the rules text; do not apply.)
- If the site shows it before the cart: do two orders (quote B) ship together for one shipping fee when checked out together? Shipping estimate for the assembled boards (not bare PCB) if visible.

## Part 4: LCSC cart check (read only, no order)
On lcsc.com, look up **C22765** (UNI-ROYAL 0603WAF1201T5E, 1.2k 0603) and **C575551** (DRV8876PWPR): stock and price for qty 100 and 6. Also **C23138** (330R 0603) stock. Do not add to cart unless the price only shows in the cart; never check out.

## Output
Write the results to `PCB/fab/quote/JLCPCB_quote_Rev22_2026-12-24.md`, screenshots to `PCB/fab/quote/rev22_preview_2/`:
one table per quote with all price lines and the difference from task 3, a summary table (A vs B vs TA6586 only; without coupon, with the best single coupon, shipping), coupon findings, preview findings for the moved parts (or "none seen"), and the LCSC lookups.
