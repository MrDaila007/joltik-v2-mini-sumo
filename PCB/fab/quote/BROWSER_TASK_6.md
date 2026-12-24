# Browser task 6: re-upload Rev 2.2 boards, check the placement preview, prepare option B (never pay or order)

You drive the owner's browser. The owner is signed in to JLCPCB. The cart from task 5 (`JLCPCB_cart_Rev22_2026-12-24.md`) has **stale files** from before commit 63a44ff: paste removed on U6/U7/C11/C13, XT30 +/- silk. Replace them with the current files.

## Hard rules
- Never click Pay, Place Order, Submit Order, Checkout / Secure Checkout. Never add or use a payment method.
- Do not enter, edit or create an address or any personal data. Do not change account settings.
- You MAY click Save to Cart and remove the **old** Rev 2.2 items from the cart. Removing a cart item must not delete uploaded files from the account. If it would, stop and report.
- Customs "Product Description": choose a generic option such as "Development board / PCBA for robot". Do not type personal data.
- Do not change parts, BOM or CPL contents. Factory R18/R19 stay 2.2k (C4190). Do not add U6/U7: they are hand-fit, so do not "fix" that shortage.
- Coupons: use only coupons already in the account. Do not claim new ones.

## Files (option B: two separate orders in one checkout)
For each board `<B>` = TA6586 and DRV8874, under `PCB/fab/quote_split/<B>/`:
- Gerber: `MiniSumo_<B>_gerber_drill.zip` (80.02 x 38.05 mm), Single PCB, tooling holes as preselected
- BOM: `assembly/<B>_JLCPCB_BOM_SMD.csv` (16 lines)
- CPL: `assembly/<B>_JLCPCB_CPL_SMD.csv` (TA6586 29 parts, DRV8874 30 parts)

Settings (same as tasks 4/5): 4 layers, FR-4 TG135, 1.6 mm, outer 1 oz / inner 0.5 oz, green mask, white silkscreen, LeadFree HASL, via covering Plugged, Remove Mark, PCB qty 5. PCBA: Economic, Top Side only, PCBA qty 2, parts By Customer. Leave Confirm Parts Placement and nitrogen at their preselected values, and record them.

## Steps
1. Create a new quote for TA6586 with the files above. In the BOM step, record detected and confirmed lines, Basic/Extended, and every shortage or warning.
2. **Placement preview (the main reason for this task).** Take a zoomed screenshot of each part and compare pin 1 / polarity / rotation with the silkscreen and pad layout:
   - both boards: U16, U18, U19, U20, U21, U22, U23, U24, KEY1, KEY3, L1, C36
   - TA6586 only: U17, R1
   - DRV8874 only: C19, C21
   - every part must sit centred on its pads, not on a neighbour or a via.
   If a part is rotated wrongly, do NOT fix it on the site. Record the part, the angle you see and the angle needed, then continue.
3. Save TA6586 to the cart.
4. Repeat steps 1-3 for DRV8874.
5. In the cart, remove the **old** TA6586 and DRV8874 Rev 2.2 items (from task 5) and the old panel item, if present. Keep only the two new items.
6. Select both new items. Choose the cheapest shipping (expected: Global Standard Direct Line). Apply the best available coupon (expected: New User SMT $10). Record goods total, weight, shipping, coupon and final total before payment. Compare with task 5 (108.21).
7. Stop there. Nothing is paid.

## Output
Write `PCB/fab/quote/JLCPCB_cart_Rev22_final_2026-12-24.md`, with screenshots in `PCB/fab/quote/rev22_final/`:
- a price table per board and the checkout total
- the placement table: part / board / OK or wrong (seen vs needed angle) / screenshot file
- every BOM warning or shortage. U6/U7 missing is expected.
- anything the site asked for that you did not fill in
