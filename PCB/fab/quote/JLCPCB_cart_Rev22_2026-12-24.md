# JLCPCB cart check, Rev 2.2 (2026-12-24, browser task 5)

All three quotes were recreated from the task 4 files and settings and saved to the cart. The cart showed shipping, weight and coupons. **Nothing was paid, ordered or checked out.** Secure Checkout was never clicked, and no payment method or address was entered. The three items are still in the cart; the owner decides.

USD, shipping to Poland (the account's preselected country). Screenshots: `rev22_cart/`.

## Before paying

- [ ] In the JLCPCB placement preview, check pin 1 and rotation against the silk for U16, U18-U24 (both boards), U17 (TA6586 only), KEY1, KEY3, L1, R1 (factory-placed on TA6586 only, hand-soldered on DRV8874), C19/C21 (DRV8874 only) and C36. Correct any part in the preview before ordering. The CPL check in [check_assembly.py](../check_assembly.py) only proves the files agree with each other.
- [ ] Secure the hand-fit motor drivers first, 2 per board (the factory order does not include U6/U7): DRV8874PWPR (C1855818) and TA6586 (C128851), both without stock at LCSC when last checked. See [purchase_rev22.csv](../selfbuild/purchase_rev22.csv).

## Result

| | A: panel, 1 item | B: TA6586 + DRV8874, 2 items in one checkout |
|---|---|---|
| Goods total | 109.00 | 107.59 (56.00 + 51.59) |
| Cart weight | 0.59 kg | 0.53 kg (one combined weight) |
| Cheapest shipping | Global Standard Direct Line, 11.51, 10-12 business days | Global Standard Direct Line, 10.62, 10-12 business days |
| Coupon applied | New User SMT $10 (one per checkout) | New User SMT $10 (one per checkout) |
| **Final total before payment** | **110.51** | **108.21** |
| Same with the cart's default DHL Express | 124.50 | 123.09 |

**B is cheaper by 2.30.**
- Its goods total is 1.41 lower: the PCB costs 2 × 13.10 against 51.64, which the higher PCBA setup and stencil costs partly offset.
- Its cheapest shipping is 0.89 lower: 0.53 kg against 0.59 kg.
- The cart charges shipping **once** for both B items. It shows one combined weight and allows one coupon for the whole checkout.
- The estimated ship date is 2026-12-30 for both. The cart notes "Order won't be shipped until all items are ready."

## Shipping methods offered in the cart

| Method | A (0.59 kg) | B (0.53 kg) | All three (1.00 kg) | Delivery time | Restriction |
|---|---|---|---|---|---|
| DHL Express (cart default) | 25.50 | 25.50 | 25.50 | 2-4 business days | ≤10000 kg |
| UPS Worldwide Express Saver | 30.88 | 30.88 | 30.88 | 4-6 business days | ≤10000 kg |
| FedEx Express | 28.04 | 28.04 | 28.04 | 4-7 business days | ≤10000 kg |
| DHL Express (DDP) | 25.50 | 25.50 | 25.50 | 2-4 business days | ≤10000 kg |
| UPS Express Saver (DDP) | 30.88 | 30.88 | 30.88 | 4-6 business days | ≤10000 kg |
| FedEx Express (DDP) | 30.26 | 30.26 | 30.26 | 4-7 business days | ≤10000 kg |
| EuroPacket | 15.78 | 15.78 | 20.88 | 6-8 business days | ≤20 kg, ≤60x60 cm |
| **Global Standard Direct Line** | **11.51** | **10.62** | 17.60 | 10-12 business days | ≤1.5 kg, ≤$150, ≤55x40 cm |
| My DHL Account / My UPS Account | 2.00 | 2.00 | 2.00 | none shown | needs your own courier account |
| Sea Shipment | not offered | disabled | disabled | none shown | 100-10000 kg |

- **Cheapest real option:** Global Standard Direct Line. "My DHL/UPS Account" at 2.00 is only a handling fee for a courier account of your own, so it is not counted.
- **GSD restriction "≤$150":** the cart still offered GSD for all three items (goods 216.59). Whether a higher declared value would be refused at checkout is unknown; checkout was not opened.
- **DHL/UPS/FedEx:** flat between 0.53 and 1.00 kg.
- **DDP and taxes:** the non-DDP couriers say EU duty and handling fees are paid by the recipient on arrival. The task 4 shipping page also says this. How GSD handles VAT/IOSS was not shown in the cart; this is unknown.

All three items selected: goods 216.59, 1.00 kg. With the default DHL 25.50 and the SMT $10 coupon the total is 232.09. With GSD it would be 216.59 + 17.60 − 10 = 224.19 (computed, not selected). One coupon only.

## Coupon rules as seen in the cart

- **One selector per checkout, one coupon at a time.** Picking another coupon replaces the current one; this was tried with PCB $6 and SMT $10 on A and on B. There is no per-item coupon.
- **The cart picks a coupon by itself.** It auto-selected SMT $10 when the items were selected. With EuroPacket it auto-selected the Shipping $10 coupon instead.
- **Coupons accepted for A and B:**
  - New User SMT $10 (orders over $2 excluding freight, until 2027/01/19): **best**.
  - New User PCB $6 (over $2, until 2027/01/19).
  - 4-Layer PCB $5 (over $5, until 2027/01/21).
- **New User Shipping $10** ("For orders over $15 on shipping", until 2027/01/19):
  - Unavailable with GSD (shipping under $15).
  - Available with EuroPacket or DHL, but it then replaces the SMT coupon.
  - EuroPacket + shipping coupon for A = 114.78, worse than GSD + SMT $10 = 110.51.
- **Not seen:** the coupon-center PCBA $20 (over $100) is not in the account (not claimed, as the brief says), so whether the cart would accept it is unknown. If it were claimed and accepted on the whole order, A would be 109.00 + 11.51 − 20 = 100.51. B's goods total is also over $100 (107.59), so B could reach 98.21 if the threshold counts the whole checkout. Both figures are untested.

## What the cart and quote pages asked for

- **Product Description** (customs, required before Save to Cart): chose the dropdown entry "Reserch\Education\DIY\Entertainment / Development Board - HS Code 847330" for all three items. No text was typed.
- **Address:** the cart did not ask for one. Shipping came from the preselected country, Poland. No address or personal data was entered.
- **"Customer #" field** per item: left empty.
- **Terms:** the line under Save to Cart says ordering means agreeing to the assembly terms. No checkbox, no payment step.
- **Region/currency menu:** it opened twice by hover. It was closed without Save, and nothing changed.

## Quotes as saved (same files and settings as task 4)

- **A** (`MiniSumo_panel_gerber_drill_Y2`): PCB 51.64 + Economic PCBA 57.36 = 109.00. 585.90 g, Panel by Customer, Different Design 2, tooling holes Added by Customer.
  - Components moved again, 16.12 → 16.11 (unit-price drift).
- **TA6586** (`..._Y3`): 13.10 + 42.90 = 56.00, 321.30 g.
- **DRV8874** (`..._Y4`): 13.10 + 38.49 = 51.59, 321.30 g.
- **B details:** tooling holes "Added by JLCPCB" as preselected. BOMs 16/16 detected and confirmed, no warnings.
- Parts unchanged: factory R18/R19 stay 2.2k C4190.

**Note for the owner:** with Different Design 2, the quote page first kept "Single PCB" preselected and priced the panel PCB at **29.74** (Special Offer 8.00 + Panel 16.54 + Surface 5.20) instead of 51.64. A was set to Panel by Customer as specified, and the 29.74 variant was not taken further. Whether JLCPCB would accept a two-design panel as "Single PCB" without re-pricing at engineering review is unknown. It is worth a question to their support before relying on it.

## Screenshots

- `A_cart_default.jpg`: A selected, default DHL + auto coupon.
- `A_shipping_methods.jpg`: A shipping list.
- `A_cart_GSD.jpg`: A with GSD.
- `A_coupons.jpg`: A coupon list.
- `A_coupons_EuroPacket.jpg`: with EuroPacket the shipping coupon becomes valid, still one only.
- `B_cart_default.jpg`, `B_shipping_methods.jpg`, `B_cart_GSD.jpg`, `B_coupons.jpg`: the same for B.
- `all3_cart.jpg`: all three items selected.
