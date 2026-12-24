# Browser task 5: JLCPCB cart check, cheapest shipping and coupons for Rev 2.2 (never pay or order)

You drive the owner's browser; the owner is signed in to JLCPCB. Previous results: `JLCPCB_quote_Rev22_2026-12-24.md` (A panel 109.01, TA6586 56.00, DRV8874 51.59).

## Goal
Find the real cheapest total including shipping for option A (panel) versus option B (TA6586 + DRV8874 as two orders in one checkout). The owner is not in a hurry: **the cheapest shipping method wins**, speed does not matter.

## Hard rules
- Never click Pay, Place Order, Submit Order, Secure Checkout or anything that charges money. Never add or use a payment method.
- This time you MAY click **Save to Cart**. If it asks for a customs "Product Description", choose the closest generic option such as "Development board / PCBA for robot" or similar wording; do not type personal data.
- Do not enter, edit or create an address or any personal data. If the cart needs an address that is not already in the account to show shipping, stop and report.
- Coupons: you may open the coupon selector in the cart to see which coupons are accepted and the resulting total. Do not claim new coupons from the coupon center and do not proceed to payment.
- Do not change parts, BOM or CPL. Factory R18/R19 stay 2.2k (C4190) as in the files.
- Use the same files and settings as task 4 (`BROWSER_TASK_4.md`). Recreate the quotes if the old drafts are gone.

## Steps
1. Save quote A (panel) to the cart. Note the cart weight shown by JLCPCB.
2. In the cart (or the shipping estimate before checkout), list **every** shipping method offered with price and delivery time (e.g. Global Standard Direct Line, JLC Global Standard, PostNL/registered air mail, DHL, FedEx...). Mark the cheapest.
3. Open the coupon selector: which coupons can be applied to A, how many at once, and the total with the best one.
4. Remove nothing yet. Now also save quote B: TA6586 and DRV8874 as two items. Select only the two B items (unselect A) and repeat steps 2-3: is shipping charged once for both items? Weight? Can one coupon be applied per item or one per checkout? Best total.
5. Optionally, all three items selected only to see how shipping scales (just record it).
6. After recording, leave the items in the cart (the owner decides) but make sure nothing is paid.

## Output
Write `PCB/fab/quote/JLCPCB_cart_Rev22_2026-12-24.md` and screenshots to `PCB/fab/quote/rev22_cart/`:
- table: option A vs option B -> goods total, weight, cheapest shipping method (name, price, days), coupons applied, final total before payment;
- full list of shipping methods for each option;
- coupon rules as observed in the cart;
- anything the cart asked for that you did not fill in.
