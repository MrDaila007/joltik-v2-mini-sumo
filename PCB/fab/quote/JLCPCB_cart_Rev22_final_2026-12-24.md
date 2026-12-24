# JLCPCB cart, Rev 2.2 final (option B), 2026-12-24

> **Stale Gerbers:** the silkscreen changed after this check (logo moved out from under SW1, labels tidied). Placement results stay valid, so items Y5/Y6 were replaced by Y7/Y8: [JLCPCB_cart_Rev22_task7.md](JLCPCB_cart_Rev22_task7.md).

Browser task 6. Both boards were uploaded again from the files after commit 63a44ff (no paste on the hand-fit top parts, XT30 +/- silk). Their placement was checked in the JLCPCB viewer, and they were saved to the cart. The old task 5 items were removed. **Nothing was paid.** Secure Checkout was not opened.

## Result

| Board | Cart item | PCB | PCBA | Total |
|---|---|---|---|---|
| TA6586 | `MiniSumo_TA6586_gerber_drill_Y5` | 13.10 | 42.90 | 56.00 |
| DRV8874 | `MiniSumo_DRV8874_gerber_drill_Y6` | 13.10 | 38.49 | 51.59 |

| Checkout (both items selected) | USD |
|---|---|
| Merchandise total | 107.59 |
| Weight | 0.53 kg |
| Shipping, Global Standard Direct Line (10-12 business days) | 10.62 |
| Coupon, New User SMT - JLCPCB | -10.00 |
| **Subtotal before payment** | **108.21** |
| Task 5 | 108.21 |
| Difference | 0.00 |
| Est. shipping date | 2026-12-30 |

The new files did not change the price.

### Price breakdown per board (Quote & Order page)

| Line | TA6586 | DRV8874 |
|---|---|---|
| Special Offer | 8.00 | 8.00 |
| Surface Finish | 5.10 | 5.10 |
| Via Covering | 0.00 | 0.00 |
| **PCB price** | **13.10** | **13.10** |
| Setup Fee | 8.24 | 8.24 |
| Stencil | 1.55 | 1.55 |
| Panel / Large Size | 0.00 / 0.00 | 0.00 / 0.00 |
| Components (16 items) | 10.19 | 8.90 |
| Extended components fee | 21.63 | 18.54 |
| SMT Assembly | 0.43 | 0.40 |
| Nitrogen reflow soldering | 0.86 | 0.86 |
| **PCBA price** | **42.90** | **38.49** |
| Build time | PCB 3 days, Assembly 3-4 days, 0.00 | same |
| Weight (quote page) | 321.30 g | 321.30 g |

## Settings used

- **Gerbers.** `quote_split/<B>/MiniSumo_<B>_gerber_drill.zip`. The site detected 80.02 x 38.05 mm on both boards.
- **PCB.** FR-4, 4 layers, 1.6 mm, FR4 TG135, Green, White silk, LeadFree HASL, outer 1 oz / inner 0.5 oz, Plugged vias, Remove Mark, Flying Probe, Single PCB, qty 5. Every other option was left as the site preselected it.
- **PCBA.** Economic, Top Side, qty 2, Parts Selection By Customer (Self-Service).
- **Values the site preselected and I left as they were:**
  - Tooling holes: Added by JLCPCB.
  - Confirm Parts Placement: **No**.
  - Nitrogen reflow soldering: **Yes (for Economic)**, 0.86 per board.
  - Packaging: Antistatic bubble film.
  - Solder Paste: High temp.
  - PCB build time: "3 days PCBA Only".
- **Product Description.** Picked from the list: "Reserch\Education\DIY\Entertainment / Development Board - HS Code 847330". Nothing was typed.

## BOM step

| Board | Detected | Confirmed | Basic | Extended | Shortages / warnings |
|---|---|---|---|---|---|
| TA6586 | 16 | 16 | 9 | 7 (L1, R4, U16/U20-U23, U17, U18, U19, U24) | none |
| DRV8874 | 16 | 16 | 10 | 6 (L1, R4, U16/U20-U23, U18, U19, U24) | none |

- **DRV8874 R18/R19.** Matched to 0603WAF2201T5E, C4190, 2.2k, as in the files. Not changed.
- **U6/U7.** Not in either factory BOM, because they are hand-fit parts. The site therefore showed no line and no warning for them. That is expected, and nothing was added.

## Placement preview

The check was done in the 2D viewer, zoomed in. For each IC, I checked that the magenta pin-1 dot of the part sits at the pin-1 mark of the silkscreen and that the body is centred on its pads. KEY1/KEY3 were checked for being centred on all four pads. Passives were checked for being centred on both pads.

| Part | Board | Result | Screenshot |
|---|---|---|---|
| U16 | TA6586 | OK, pin 1 at mark | `TA_U16_U23_KEY1_KEY3.jpg` |
| U17 | TA6586 | OK, pin 1 at bottom-left mark | `TA_U17_U20_U21_U22_U23_U24.jpg` |
| U18 | TA6586 | OK | `TA_U18_U19_L1_C36_R1.jpg` |
| U19 | TA6586 | OK | `TA_U18_U19_L1_C36_R1.jpg` |
| U20, U21, U22 | TA6586 | OK | `TA_U17_U20_U21_U22_U23_U24.jpg` |
| U23, U24 | TA6586 | OK | `TA_U17_U20_U21_U22_U23_U24.jpg` |
| KEY1, KEY3 | TA6586 | OK, centred on 4 pads | `TA_U16_U23_KEY1_KEY3.jpg` |
| L1 | TA6586 | Centred between its 2 pads; see note | `TA_L1_selected.jpg` |
| C36 | TA6586 | OK | `TA_U18_U19_L1_C36_R1.jpg` |
| R1 | TA6586 | OK, vertical, centred | `TA_U18_U19_L1_C36_R1.jpg` |
| U16 | DRV8874 | OK | `DRV_U16_U20_U21_left.jpg` |
| U18, U19 | DRV8874 | OK | `DRV_U18_U19_C19_C21_close.jpg` |
| U20, U21 | DRV8874 | OK | `DRV_U16_U20_U21_left.jpg`, `DRV_U21_U22_U23_U24_KEY1_KEY3.jpg` |
| U22, U23 | DRV8874 | OK | `DRV_U21_U22_U23_U24_KEY1_KEY3.jpg` |
| U24 | DRV8874 | OK, 90°, pin 1 at mark | `DRV_U21_U22_U23_U24_KEY1_KEY3.jpg` |
| KEY1, KEY3 | DRV8874 | OK, 270°, centred on 4 pads | `DRV_U21_U22_U23_U24_KEY1_KEY3.jpg` |
| L1 | DRV8874 | Centred between its 2 pads; see note | `DRV_right_U18_U19_L1_C36_C19_C21.jpg` |
| C36 | DRV8874 | OK | `DRV_right_U18_U19_L1_C36_C19_C21.jpg` |
| C19, C21 | DRV8874 | OK, centred | `DRV_U18_U19_C19_C21_close.jpg` |

No part was rotated wrongly or sat on a neighbour or a via. Nothing was changed on the site.

**L1 (C54620127, PNR4020).** JLCPCB has no 2D or 3D model for this part, so the viewer shows only a centre marker, in both 2D and 3D. The marker sits exactly midway between the two pads. The body orientation cannot be seen in the preview. The inductor has no polarity, so the only possible error is 90°. Check it in the DFM preview after ordering.

## Cart cleanup

- **Removed:** the task 5 items `MiniSumo_panel_gerber_drill_Y2`, `MiniSumo_TA6586_gerber_drill_Y3` and `MiniSumo_DRV8874_gerber_drill_Y4`.
- **Kept:** Y5 and Y6 only.
- **Uploaded files are not deleted.** The confirmation said only "Are you sure you want to delete this item?". I deleted Y2 first and then reopened Upload History on the quote page. It showed the same 9 entries as before, including both panel entries. Only after that did I delete Y3 and Y4.
- **Upload History has one stray entry.** My first DRV8874 upload stopped at 96%, so the newest entry is an unused PCB upload of DRV8874. It is not in the cart.

## Shipping methods (Poland, 0.53 kg)

| Method | Cost | Time | Limits |
|---|---|---|---|
| DHL Express (default) | 25.50 | 2-4 bd | |
| UPS Worldwide Express Saver | 30.88 | 4-6 bd | |
| FedEx Express | 28.04 | 4-7 bd | |
| DHL Express (DDP) | 25.50 | 2-4 bd | |
| UPS Express Saver (DDP) | 30.88 | 4-6 bd | |
| FedEx Express (DDP) | 30.26 | 4-7 bd | |
| EuroPacket | 15.78 | 6-8 bd | ≤20 kg |
| **Global Standard Direct Line** | **10.62** | 10-12 bd | ≤1.5 kg, ≤$150, ≤55x40 cm |
| My DHL / My UPS Account | 2.00 | - | needs own courier account, not used |
| Sea Shipment | - | - | 100-10000 kg, not selectable |

## Coupons (already in the account; none claimed)

- **Valid:**
  - New User PCB $6 (over $2 ex freight, until 2027/01/19).
  - 4-Layer PCB $5 (over $5, until 2027/01/21).
  - **New User SMT $10** (over $2 ex freight, until 2027/01/19). Selected automatically, and the best of the three.
- **Unavailable:** New User Shipping $10, because shipping must be over $15.
- **One coupon per checkout.**

## Not filled in

- **Address.** The cart did not ask for one. Poland was already set as the country.
- **Customer # fields** on each item: left empty.
- **Remark** on the quote page: left empty.
- **"I agree to the Terms and Conditions of JLCPCB assembly Service".** The site had it ticked already. I did not click it.
- **Region/currency menu.** It opened by hover once in the cart. I closed it without Save.

## Screenshots (`rev22_final/`)

- **Overviews:** `TA_overview.jpg`, `DRV_overview.jpg`.
- **Placement:** the files named in the table above.
- **Quotes:** `TA_quote_order.jpg`, `DRV_quote_order.jpg`.
- **Cart:** `cart_shipping_methods.jpg`, `cart_shipping_methods_2.jpg`, `cart_coupons.jpg`, `cart_final_GSD_SMT10.jpg`.
