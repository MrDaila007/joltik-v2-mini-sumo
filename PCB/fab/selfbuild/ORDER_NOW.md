# Order now

## Rev 2.2 (current; owner places the order and pays)

1. JLCPCB, option B: two separate orders, TA6586 and DRV8874, each with its own `../quote_split/<BOARD>/MiniSumo_<BOARD>_gerber_drill.zip`, `*_JLCPCB_BOM_SMD.csv` and `*_JLCPCB_CPL_SMD.csv`.
2. 4 layers, 1.6 mm, 1 oz / 0.5 oz, **green** mask, white silk, LeadFree HASL, Plugged vias. PCB Assembly: **Economic, Top side**. Check every IC and switch in the placement preview.
3. Shipping: GSD. Apply the coupon. Details and prices: `../quote/JLCPCB_cart_Rev22_2026-12-24.md` (quoted before the round-1 re-export: re-upload these files, do not pay for an older cart item).
4. Hand parts: `purchase_rev22.csv` / `purchase_rev22.md`. Assembly: `checklist_<BOARD>.md` (read the jumper and polarity steps).
5. DRV8874 board: DRV8874PWPR with the factory 2.2k. DRV8876 + R18/R19 1.2k (C22765) is a fallback only.

## Rev 2.1 (superseded)

Do not order or buy from anything below.

### Both variants, minimum price (bare boards)

Decision 2026-12-22: option (b) of `order_recipe_JLCPCB.md`, two separate Single PCB orders in one JLCPCB cart, no assembly, self-soldering.

### JLCPCB cart (owner clicks, nothing ordered by agents)
1. Upload `../quote_split/TA6586/MiniSumo_TA6586_gerber_drill.zip`, set the fields from `order_recipe_JLCPCB.md` "Board form fields", Delivery format **Single PCB**, qty 5. Expected 18.10 USD (quoted 2026-12-22). Add the stencil from the same Gerber (top + bottom). Save to cart.
2. Same with `../quote_split/DRV8874/MiniSumo_DRV8874_gerber_drill.zip`. Expected 18.10 USD. Stencil. Save to cart.
3. Check in the cart: both boards 4 layers, 80.02 x 38.05 mm, white/black, LeadFree HASL, Plugged; stencil price and DHL shipping (unknown so far). Review the Gerber viewer of each board before paying.
Do NOT upload the panel file as Single PCB (two designs, JLCPCB charges extra or holds the order).

### LCSC cart
`purchase_LCSC.csv`, column Order_2TA_2DRV (2 x TA6586 + 2 x DRV8874). Without the DRV8874PWPR line (0 stock); DRV8874PWPR 5-6 pcs bought separately from an official distributor (owner decision 2026-12-24); DRV8876 + 1.2k only as a fallback.
Not from LCSC: TA6586 driver C128851 (0 stock, buy elsewhere or reuse), OLED, HC-06, motor wires, XT30 on the battery side.

### DRV8876 fallback note (DRV8874 board, only if DRV8874PWPR cannot be bought)
U6/U7 = DRV8876PWPR, R18/R19 = 1.2k (C22765, not 2.2k): ITRIP about 1.25 A. Higher Rds(on) (700 vs 200 mOhm); at 1.5 A (1.0k) the thermal model reaches shutdown after about 40-85 s of stall, at 1.25 A it stays below 140 C for 3 min (calculated, PCB/reports/review/2026-12-24-drv-thermal-experiment.md). When DRV8874PWPR is back, swap U6/U7 and return R18/R19 to 2.2k. Details: `DRV8874_sourcing.md`.
