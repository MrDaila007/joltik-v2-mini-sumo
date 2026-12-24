# JLCPCB cart, Rev 2.2 after silkscreen cleanup (task 7), 2026-12-24

Both boards were uploaded again with the Gerbers from commit 70d0be3 and saved to the cart. The old items Y5 and Y6 were removed after both new items were saved. **Nothing was paid.** Secure Checkout was not opened.

## Result

| Board | Cart item | PCB | PCBA | Total |
|---|---|---|---|---|
| TA6586 | `MiniSumo_TA6586_gerber_drill_Y7` | 13.10 | 42.90 | 56.00 |
| DRV8874 | `MiniSumo_DRV8874_gerber_drill_Y8` | 13.10 | 38.49 | 51.59 |

| Checkout (both items selected) | USD |
|---|---|
| Merchandise total | 107.59 |
| Weight | 0.53 kg |
| Shipping, Global Standard Direct Line (10-12 business days) | 10.62 |
| Coupon, New User SMT (already in the account, preselected) | -10.00 |
| **Subtotal before payment** | **108.21** |
| Expected (task 6) | 108.21 |
| Est. shipping date | 2026-12-30 |

Every price line and every shipping price is the same as in [task 6](JLCPCB_cart_Rev22_final_2026-12-24.md).

## Files

| Zip | SHA-256 |
|---|---|
| `quote_split/TA6586/MiniSumo_TA6586_gerber_drill.zip` | `28f58fa106ad622c67906470b6f6892875456cf0c7d92958b15d93fd4914db8c` |
| `quote_split/DRV8874/MiniSumo_DRV8874_gerber_drill.zip` | `2b756f19f310f520a824210c7e23a1fba525cbbeb901c957df87868ea9e681b2` |

Local check against 63a44ff, the files used in task 6: outside the silkscreen layers, the text Gerber, drill, report and job files differ only in their creation dates. BOM and CPL did not change. The zip contents match the `gerber_drill/` folders.

## Silkscreen (JLCPCB Gerber Viewer, 2D)

| Check | Board | Result | Screenshot |
|---|---|---|---|
| "JOLTIK" to the right of U24, no character on top | TA6586 | OK | `TA_silk_top.jpg` |
| Character above KEY3, "JOLTIK" right next to it | DRV8874 | OK | `DRV_silk_top.jpg` |
| KEY1 and KEY3 labels to the left of their buttons | DRV8874 | OK | `DRV_silk_top.jpg` |
| Only the SW1 outline and text inside the switch outline | both | OK | `TA_silk_top.jpg`, `DRV_silk_top.jpg` |
| Whole character on the bottom | TA6586 (near R9/R10) | OK | `TA_silk_bottom.jpg` |
| Whole character on the bottom | DRV8874 | OK | `DRV_silk_bottom.jpg` |

## Settings and BOM

- **Settings.** Same as task 6. Left as preselected: tooling holes Added by JLCPCB, Confirm Parts Placement **No**, nitrogen reflow **Yes (for Economic)** at 0.86 per board, build time 3 days PCBA Only.
- **Product Description.** "Development Board - HS Code 847330", picked from the list.
- **BOM.** 16 detected and 16 confirmed on both boards. TA6586 9 Basic + 7 Extended, DRV8874 10 Basic + 6 Extended. No shortages or warnings. DRV8874 R18/R19 are C4190 (2.2k). U6/U7 are hand-fit and not in the BOM, as expected.

## Placement preview

Pin-1 dots are at the silkscreen marks and the parts are centred on their pads.

| Parts | Board | Result | Screenshot |
|---|---|---|---|
| U16, U17, U20-U24, KEY1, KEY3 | TA6586 | OK | `TA_left_U16_U17_U20-U24_KEY.jpg` |
| U18, U19 | TA6586 | OK | `TA_right_U18_U19.jpg` |
| U16, U20-U24, KEY1, KEY3 | DRV8874 | OK | `DRV_left_U16_U20-U24_KEY.jpg` |
| U18, U19 | DRV8874 | OK | `DRV_right_U18_U19.jpg` |

There is no U17 on the DRV8874 board. L1 (C54620127) still has no JLCPCB model, so its body orientation cannot be seen. Check it in the DFM preview after ordering.

## PCBA $20 coupon (checked 2026-12-25)

Claimed from the coupon center at the owner's request; valid until 2027-01-23 (the cart shows 2027-01-24). Condition: "For orders over $100 excluding freight". With both boards selected the cart lists it under **Unavailable coupons**, although the goods total is 107.59. The site gives no reason. This fits a threshold that counts only the PCBA part (42.90 + 38.49 = 81.39). New User SMT $10 stays the best coupon and the total stays 108.21. Screenshot: `cart_coupon_PCBA20_unavailable.jpg`.

## Not done or not known

- Customer # and Remark were left empty. The cart did not ask for an address.
- Checkout was not opened, so tax and the final acceptance of Global Standard Direct Line (limit $150) are unknown.
- Upload History was not checked again after Y5 and Y6 were removed. In task 6 it kept the files after a cart item was deleted.

## Screenshots (`rev22_task7/`)

Besides the files above: `TA_overview.jpg`, `DRV_overview.jpg`, `TA_quote_order.jpg`, `DRV_quote_order.jpg`, `cart_shipping_methods.jpg`, `cart_coupons.jpg`, `cart_final_GSD_SMT10.jpg`. Order codes are masked in the cart screenshots because they contain the account number.
