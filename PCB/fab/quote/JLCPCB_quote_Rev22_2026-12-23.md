# JLCPCB quote, Rev 2.2 (2026-12-23, read-only)

Browser task 3 (`BROWSER_TASK_3.md`). Nothing was saved to the cart, applied, claimed or paid. Prices are in USD as shown on the site, with the shipping country preselected as Poland.

Common settings for all quotes:
- PCB: 4 layers, FR-4 TG135, 1.6 mm, outer 1 oz / inner 0.5 oz, green mask, white silkscreen, LeadFree HASL, via covering Plugged, Remove Mark, PCB qty 5.
- PCBA: Economic, Top Side, PCBA qty 2 (Economic preselects 5), parts By Customer.
- Confirm Parts Placement: preselected "No", left as is.
- PCBA advanced options as preselected:
  - Bake, Photo confirmation, Cleaning, Conformal coating, Special stencil, Depanel, Flying probe and Function test: No.
  - Packaging: Antistatic bubble film. Solder paste: High temp.
  - **Nitrogen reflow: "Yes (for Economic)"**. This explains the 0.86 Nitrogen line in every quote.
- The terms checkbox was already ticked.

Each final page shows a "Product Description" field before SAVE TO CART, so every quote stopped there.

## Quote A: panel, one order

File `quote/MiniSumo_panel_gerber_drill.zip`. The site detected 4 layers, 98.1 x 80.02 mm.
- **Different Design 2:** the site switches to Panel by Customer and greys out Single PCB and Panel by JLCPCB. The Column/Row field disappears.
- Tooling holes set to "Added by Customer".
- **Economic is selectable with Different Design 2.** Both Sides is greyed.

| Line | USD |
|---|---|
| Engineering fee | 25.00 |
| Via Covering | 0.00 |
| Panel | 16.54 |
| Surface Finish | 5.20 |
| Board | 4.90 |
| **PCB price** | **51.64** |
| Setup Fee | 8.24 |
| Stencil | 1.55 |
| Panel (PCBA) | 8.24 |
| Large Size | 0.00 |
| Components (18 items) | 16.18 |
| Extended components fee | 21.63 |
| SMT Assembly | 0.73 |
| Nitrogen reflow soldering | 0.86 |
| **Economic PCBA price** | **57.43** |
| Build time: PCB 3 days / Assembly 3-4 days | 0.00 / 0.00 |
| **Total** | **109.07** |
| Weight | 585.90 g |

- **BOM:** 18 detected, 18 confirmed. 11 Basic / 7 Extended. No warning, shortage or "do not place"; C90755 showed no stock message. KEY C318884 is now Basic.
- **Shipping:** on the PCB step the site showed an estimate of DHL Express 22.23, 2-4 business days, for 0.26 kg (bare PCB weight). No shipping figure for the assembled 585.90 g was shown before the cart.

## Quote B: two single boards, two orders

Both boards were detected as 4 layers, 38.05 x 80.02 mm, Single PCB.
- **Tooling holes:** preselected "Added by JLCPCB" and kept. The tooltip says: "Typically, we will add two tooling holes of 1.152mm diameter on opposite corners of PCB".
- No price line for the tooling holes was shown, and no message about edge rails or a size change.
- PCB-step shipping estimate for each board: DHL Express 22.23, 2-4 business days, 0.18 kg.

| Line | TA6586 | DRV8874 |
|---|---|---|
| Special Offer | 8.00 | 8.00 |
| Via Covering | 0.00 | 0.00 |
| Surface Finish | 5.10 | 5.10 |
| **PCB price** | **13.10** | **13.10** |
| Setup Fee | 8.24 | 8.24 |
| Stencil | 1.55 | 1.55 |
| Panel | 0.00 | 0.00 |
| Large Size | 0.00 | 0.00 |
| Components (16 items) | 10.25 | 8.90 |
| Extended components fee | 21.63 | 18.54 |
| SMT Assembly | 0.43 | 0.40 |
| Nitrogen reflow soldering | 0.86 | 0.86 |
| **Economic PCBA price** | **42.96** | **38.49** |
| Build time PCB 3 days / Assembly 3-4 days | 0.00 / 0.00 | 0.00 / 0.00 |
| **Total** | **56.06** | **51.59** |
| Weight | 321.30 g | 321.30 g |
| BOM detected / confirmed | 16 / 16 | 16 / 16 |
| Basic / Extended | 9 / 7 | 10 / 6 |
| Warnings | none | none |

B total is 107.65 for two orders. Whether the shipping of the two orders is combined could not be seen without going to checkout, so it is unknown.

## Quote C: TA6586 only

This is the same order as the TA6586 half of B: **56.06**.

## Coupons (read only, nothing claimed or applied)

Site rule (Coupon Terms): "Only one coupon can be applied to any order." Each collected coupon can be used once.

Already in the account (Unused Coupons):

| Coupon | Value | Condition as shown | Valid until | Fits |
|---|---|---|---|---|
| New User SMT - JLCPCB | 10.00 | orders over $2 excluding freight | 2027/01/19 | A, B (one of the two orders), C |
| New User PCB - JLCPCB | 6.00 | orders over $2 excluding freight | 2027/01/19 | A, B, C |
| 4-Layer PCB $5 | 5.00 | orders over $5 excluding freight | 2027/01/20 | A, B, C |
| New User Shipping - All Services | 10.00 | orders over $15 on shipping | 2027/01/19 | shipping; whether it stacks with a product coupon is unknown |

The rest are for stencil, layout, flex heater, CNC, 3DP and JLCMC, and do not fit. The "Details" pop-ups did not open, so detailed terms are unknown.

Offered in the coupon center, not claimed:
- PCBA Special Offer 9.00 and 6.00: "For orders over $1 excluding freight", valid until 2026/12/30.
- PCBA $20: "For orders over $100 excluding freight", valid 30 days after claim. A might reach the threshold (109.07), but whether the threshold counts the PCBA part alone (57.43) is unknown.
- PCBA $10 / PCB $10 "EasyEDA Design": these are for EasyEDA designs, so they probably do not fit a KiCad design (not confirmed).

The table below uses my own arithmetic with the largest coupon already in the account, one per order. The site did not show these totals.

| Quote | Without coupon | With coupon | Coupon used |
|---|---|---|---|
| A | 109.07 | 99.07 | SMT 10 |
| B | 107.65 | 91.65 | SMT 10 on TA6586 (46.06), PCB 6 on DRV8874 (45.59) |
| C | 56.06 | 46.06 | SMT 10 |
| Shipping | DHL Express 22.23 estimate for bare PCB weight only; assembled shipping unknown | | |

## Placement preview

I checked the panel preview in 2D at high zoom. The TA6586 and DRV8874 split CPLs have the same rotations as the panel CPL for every part (checked by script), and their previews look the same at overview zoom.

| Part | Result |
|---|---|
| U16, U20, U21, U22, U23, U24 (SOT-23-5), DRV +100 | Pin-1 dot under the silk triangle. OK |
| U17 (TSSOP-14) | Pin-1 dot at the lower-left pin, next to the silk triangle. OK |
| U18 / U118 (TSOT-23-6, CPL 270) | Vertical, pin-1 dot top-left under the triangle. OK |
| U19 / U119 (VSSOP-10) | Pin-1 dot top-left at the silk mark. OK |
| KEY1, KEY3 (CPL 0) | Pads are at x ±3 mm and y ±1.875 mm, wider than tall. The model's four legs point left and right onto them. Not turned. OK |
| KEY101, KEY103 (CPL 270) | Rotated with the footprint (legs up and down). OK |
| L1 / L101 | No body model is drawn, only a small marker centred between the two pads. Position OK. Screenshot: `rev22_preview/panel_L1_marker_only.jpg` |
| C11, C13, DRV U6/U7 | Empty footprints, not placed, as intended |

**No rotation, mirror or off-pad errors seen**, so no CPL rotation changes are needed. Screenshots are in `rev22_preview/`.

Notes:
- The first panel preview hung on "Processing files" for more than a minute. A page reload fixed it.
- The JLCPCB draft is left on the DRV8874 quote page. Nothing was saved to the cart.
