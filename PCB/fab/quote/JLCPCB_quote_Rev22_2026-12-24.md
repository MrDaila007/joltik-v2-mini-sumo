# JLCPCB re-quote, Rev 2.2 after the review fixes (2026-12-24, read-only)

This is browser task 4. It uses the new Rev 2.2 exports (a6f86f4 / 072657b, files dated Dec 24 05:01). Compared with task 3, the copper changed and these factory-placed parts moved: R1, C36 (TA6586), and C19, C21, C36 (DRV8874; C119, C121, C136 on the panel).

Nothing was saved to the cart. Nothing was claimed, applied, ordered or paid, and no old draft was deleted. Prices are in USD as shown, with shipping to Poland preselected. Every quote stopped at the "Product Description" field before SAVE TO CART.

Screenshots: `rev22_preview_2/`.

## Common settings (same as task 3)

- **PCB:** 4 layers, FR-4 TG135, 1.6 mm, 1 oz outer / 0.5 oz inner, green mask, white silkscreen, LeadFree HASL, Plugged, Remove Mark, qty 5.
- **PCBA:** Economic, Top Side, qty 2 (5 was preselected), parts By Customer.
- **Preselected values, left as they were:**
  - Confirm Parts Placement "No";
  - Nitrogen reflow "Yes (for Economic)";
  - terms box ticked.
  - Other advanced options: as in task 3 (bubble film packaging, high-temp paste, everything else No).
- **Tooling holes:** preselected "Added by JLCPCB" on all three quotes. A was changed to "Added by Customer" as the brief asks; B was left as preselected.

## Quote A: panel, one order

`quote/MiniSumo_panel_gerber_drill.zip`: 4 layers, 98.1 x 80.02 mm, Different Design 2 → Panel by Customer.

- BOM: 18/18 parts detected and confirmed, 11 Basic / 7 Extended, no warnings, no shortages.
- CPL: 59 parts.

| Line | Task 3 | Task 4 | Diff |
|---|---|---|---|
| Engineering fee | 25.00 | 25.00 | 0 |
| Via Covering | 0.00 | 0.00 | 0 |
| Panel (PCB) | 16.54 | 16.54 | 0 |
| Surface Finish | 5.20 | 5.20 | 0 |
| Board | 4.90 | 4.90 | 0 |
| **PCB price** | 51.64 | **51.64** | 0 |
| Setup fee | 8.24 | 8.24 | 0 |
| Stencil | 1.55 | 1.55 | 0 |
| Panel (PCBA) | 8.24 | 8.24 | 0 |
| Large Size | 0.00 | 0.00 | 0 |
| Components (18 items) | 16.18 | 16.12 | -0.06 |
| Extended components fee | 21.63 | 21.63 | 0 |
| SMT Assembly | 0.73 | 0.73 | 0 |
| Nitrogen reflow | 0.86 | 0.86 | 0 |
| **Economic PCBA price** | 57.43 | **57.37** | -0.06 |
| Build time | PCB 3 days, assembly 3-4 days, 0.00 | same | |
| **Total** | 109.07 | **109.01** | -0.06 |
| Weight | 585.90 g | 585.90 g | |

- **Why −0.06:** the part unit prices moved overnight. The biggest change is C90755, 1.3804 → 1.3220 (×2 lines = −0.058). Smaller ones:
  - C28323: 0.0724 → 0.0684;
  - C1729: 0.0308 → 0.0312;
  - C728306: 0.9984 → 0.9990;
  - C2071056: 1.8428 → 1.8432;
  - C2864837: 7.3836 → 7.3852;
  - C128416: 1.8120 → 1.8125.
- The new files do not change the price: the copper changes and moved parts add no line.
- PCB-step shipping estimate (bare PCB, 0.26 kg): DHL Express 22.23, 2-4 business days.

## Quote B: two single boards, two orders

Both boards: 4 layers, 38.05 x 80.02 mm, Single PCB, tooling holes "Added by JLCPCB" (preselected).

### TA6586

- BOM: 16/16 detected and confirmed, 9 Basic / 7 Extended, no warnings.
- CPL: 29 parts.

| Line | Task 3 | Task 4 | Diff |
|---|---|---|---|
| Special Offer | 8.00 | 8.00 | 0 |
| Via Covering | 0.00 | 0.00 | 0 |
| Surface Finish | 5.10 | 5.10 | 0 |
| **PCB price** | 13.10 | **13.10** | 0 |
| Setup fee | 8.24 | 8.24 | 0 |
| Stencil | 1.55 | 1.55 | 0 |
| Panel / Large Size | 0 / 0 | 0 / 0 | 0 |
| Components (16 items) | 10.25 | 10.19 | -0.06 |
| Extended components fee | 21.63 | 21.63 | 0 |
| SMT Assembly | 0.43 | 0.43 | 0 |
| Nitrogen reflow | 0.86 | 0.86 | 0 |
| **Economic PCBA price** | 42.96 | **42.90** | -0.06 |
| **Total** | 56.06 | **56.00** | -0.06 |
| Weight | 321.30 g | 321.30 g | |

- **Why −0.06:** the same unit-price drift:
  - C90755: 1.3804 → 1.3220;
  - C28323: 0.0362 → 0.0342;
  - other small ±0.0008 changes.

### DRV8874

- BOM: 16/16 detected and confirmed, 10 Basic / 6 Extended, no warnings.
- CPL: 30 parts.
- PCB-step shipping estimate (bare PCB, 0.18 kg): DHL Express 22.23, 2-4 business days.

| Line | Task 3 | Task 4 | Diff |
|---|---|---|---|
| Special Offer / Via / Surface | 8.00 / 0.00 / 5.10 | 8.00 / 0.00 / 5.10 | 0 |
| **PCB price** | 13.10 | **13.10** | 0 |
| Setup fee / Stencil | 8.24 / 1.55 | 8.24 / 1.55 | 0 |
| Panel / Large Size | 0 / 0 | 0 / 0 | 0 |
| Components (16 items) | 8.90 | 8.90 | 0 |
| Extended components fee | 18.54 | 18.54 | 0 |
| SMT Assembly | 0.40 | 0.40 | 0 |
| Nitrogen reflow | 0.86 | 0.86 | 0 |
| **Economic PCBA price** | 38.49 | **38.49** | 0 |
| **Total** | 51.59 | **51.59** | 0 |
| Weight | 321.30 g | 321.30 g | |

- **No change:** the small price movements cancel out.
- **BOM note (not changed, as the brief says):** the factory BOMs still list R18/R19 (R118/R119 on the panel) as 2.2k C4190. Commit 5888b7d put 1.2k C22765 only in the `selfbuild/` files. If the DRV8876 stand-in needs 1.2k from the factory, the JLCPCB BOM must be regenerated.

## Summary

Coupons: only one coupon per order (site terms).

| Option | Total without coupon | Best single coupon (my reading) | With coupon | Shipping estimate, DHL Express to Poland |
|---|---|---|---|---|
| A: panel, 1 order | 109.01 | PCBA $20 (orders over $100 excl. freight; not claimed) if the threshold counts the whole order; otherwise New User SMT $10 from the account | 89.01 (or 99.01 with SMT $10) | 0.59 kg: 25.50 |
| B: TA6586 + DRV8874, 2 orders | 107.59 | No single order is over $100, so PCBA $20 does not fit. New User SMT $10 on one order | 97.59 | together 0.64 kg: 25.50 if combined (unknown); separately 2 × 22.23 = 44.46 |
| TA6586 only | 56.00 | New User SMT $10 (over $2) | 46.00 | 0.32 kg: 22.23 |

How the shipping figures were obtained:
- **Calculator:** the public shipping calculator at `jlcpcb.com/shipping`, with the weights the quotes showed for the assembled boards.
- **0.32 kg:** UPS 24.23, FedEx 23.77, EuroPacket 13.24, Global Standard Direct Line 7.50.
- **0.59 kg:** UPS 30.88, FedEx 28.04, EuroPacket 15.78, GSD 11.51.
- **0.64 kg:** UPS 30.88, FedEx 28.04, EuroPacket 17.06, GSD 12.25.
- **Not included:** the New User Shipping $10 coupon (shipping over $15). Whether it combines with a PCBA coupon is unknown.

## Coupon findings (read only)

- **PCBA $20 (coupon center):**
  - The card says "For orders over $100 excluding freight" and "Valid for 30 days" (counted from claiming; it was not claimed).
  - The Details tooltip only repeats "$20 off for orders over $100" and the region note. See `rev22_preview_2/coupon_PCBA20_details.jpg`.
  - **Whole order or PCBA part only: unknown.** The site does not say. A totals 109.01, but its PCBA part is 57.37. If the threshold counts only PCBA, A does not qualify.
- **One coupon per order or per checkout:**
  - Both the coupon center and the help article "Coupon Terms and Conditions" (updated Jul 05 2023) say only one coupon per order.
  - Whether a checkout with two cart items counts as one order or two: **unknown**. The cart/checkout page was not reached, because nothing was saved to the cart.
- **Do the two B orders ship together for one fee: unknown.** The shipping and coupon pages say nothing about it, and the checkout page was not reached.
- **Other coupons:**
  - PCBA Special Offer $9 and $6, both until 2026/12/30.
  - 4-Layer PCB $5, already in the account ("Use Now"), until 2027/01/20.
  - The task 3 account coupons were not re-opened.

## Preview of the moved parts (Economic PCBA viewer, top-down)

All moved parts sit centred on their two pads and overlap no other part and no via.

| Board | Part | Result | Screenshot |
|---|---|---|---|
| Panel / TA6586 | R1 (rot 90, now at 64.9 / 16.0) | Vertical, centred, between U19 and R4, clear of the hole | `panel_R1.jpg`, `TA6586_overview.jpg` |
| Panel / TA6586 | C36 | Horizontal, top right next to C34 and L1 | `panel_TA_C36_U18_U19_R1.jpg`, `TA6586_overview.jpg` |
| Panel | C119, C121 (rot 180) | Horizontal, right of the empty U106/U107 footprints, below C118/C120 | `panel_DRV_C119_C121.jpg` |
| Panel | C136 | Horizontal, top right next to C134 | `panel_DRV_C136_U118.jpg` |
| DRV8874 | C19, C21, C36 | Same as on the panel | `DRV8874_overview.jpg` |

- **Silkscreen note:** on the DRV board the C36/C136 reference text sits vertically left of U18/U118, not next to the part. This is silkscreen only.

Quick re-check against task 3:
- **Same as task 3:** U16-U24 / U116-U124, KEY1/KEY3 / KEY101/KEY103 (4 legs on 4 pads), L1/L101, U18/U118 (pin 1 top-left, as fixed in task 3). The CPL diff against the old export changes only R1, C36, C119, C121 and C136.
- **Not placed, by design:** C11, C13 (and C111, C113), and DRV U6/U7 (U106/U107). Their footprints show empty.

## Part lookups (part 4)

- **LCSC: not done.** `lcsc.com/product-detail/...` redirects to a personal-data form ("infoCollect") with a "We've updated our Terms" accept dialog. Both are off limits by the hard rules, so the LCSC numbers are **unknown**.
- **JLCPCB Parts instead:** the same C numbers were read on `jlcpcb.com/partdetail/...`. This is JLCPCB's assembly stock, not LCSC retail stock.

| Part | Type | In stock | Available | Price at qty 6 | Price at qty 100 |
|---|---|---|---|---|---|
| C22765 0603WAF1201T5E 1.2k 0603 | Basic | 1,413,738 | 1,217,532 | 0.0026 (1+ tier) | 0.0026 (1+ tier; next tier 1000+ 0.0020) |
| C575551 DRV8876PWPR | Extended | 16,012 | 15,336 | 0.7278 (1+ tier) | 0.4738 (100+ tier) |
| C23138 0603WAF3300T5E 330R 0603 | Basic | 3,723,275 | 3,095,217 | not asked | not asked |

- The DRV8876PWPR tiers are 1+ 0.7278, 10+ 0.6171, 30+ 0.5373, 100+ 0.4738, 500+ 0.4526, 1000+ 0.4396.
