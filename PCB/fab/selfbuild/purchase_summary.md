> **Rev 2.2 note (2026-12-22):** only `assembly_*.pdf` and `checklist_*.md` here are updated for Rev 2.2 (JLCPCB places the top SMD; see `../README.md`). The order recipe, `ORDER_NOW.md`, `purchase_LCSC.csv` and `purchase_summary.md` are **Rev 2.1** (bare boards, all parts by hand, white mask): do not buy or order from them.

# Self-build parts purchase (LCSC prices seen 2026-12-22, USD)

| Plan | LCSC merchandise |
|---|---|
| 2 x TA6586 + 2 x DRV8874 | 51.97 |
| 2 x TA6586 only | 31.97 |

Shipping, taxes, handling fees: unknown, check cart. Bare PCBs, solder paste and flux are not included.

## Not included in the totals (both block a complete robot)

- **TA6586 (C128851), 4 pcs, both plans:** stock 0 at LCSC and JLC. Buy elsewhere (AliExpress / local shop), price unknown. The V1 robot also uses TA6586, so check for spares on hand (unverified).
- **DRV8874PWPR, 4 pcs, 2+2 plan:** no stock; earliest known supply DigiKey 2027-02-22 (seen 2026-12-21, not re-checked).
- OLED 0.91in I2C module (1 per board) and HC-06 (1 per board, optional): not from LCSC, price unknown.
- Motor wires, battery-side XT30 connector.
- Spares of ICs are not ordered; only MOQ rounding gives spare parts. Add 1 spare of each IC if reflow risk matters.

## Top 10 cost lines

| Part | Order 2+2 | USD | Order 2 TA | USD |
|---|---|---|---|---|
| C5350143 RP2040-Zero | 4 | 24.06 | 2 | 12.03 |
| C2864837 INA237AIDGSR | 4 | 7.45 | 2 | 3.73 |
| C2071056 AP63205WU-7 | 4 | 1.87 | 2 | 0.94 |
| C128416 TS5A3167DBVR | 5 | 1.83 | 5 | 1.83 |
| C3445246 FZ470UF25V90RV0113 | 10 | 1.71 | 5 | 0.86 |
| C12891 CL31A226KAHNNNE | 20 | 1.61 | 20 | 1.61 |
| C90755 SN74LV4T125PWR | 2 | 1.40 | 2 | 1.40 |
| C7394021 SN74LVC1G17DBVR(UMW) | 20 | 1.25 | 10 | 0.63 |
| C99101 XT30U-M | 5 | 1.16 | 5 | 1.16 |
| C2977610 2.54-1*40 | 2 | 0.92 | 1 | 0.46 |

## Alternatives found

- 100nF 0805: C49678 has LCSC stock 60 -> C282732 (CCTC TCC0805X7R104K500DT, 50V X7R 10%).
- TSOP34838 (C44620, 0.87 @1) -> IRM-3638T (C42421366): same pin order and 2.54 pitch, 2.7-5.5V. **Proposed, owner to approve**: body shape differs. Original alternative if rejected: TSOP38238 C141632 (0.64 @1, pinout not checked here).
- RP2040-Zero: LCSC 6.02 each is probably the dearest way to buy it; AliExpress price unknown. It is the largest line in the totals.
- Hanxia KEY switch C49234124: in stock (246580), no change.

## Unverified

- Datasheets not read for: C282732, headers, XT30U-M, and all other unchanged parts (codes taken from the owner-approved BOM; stock/price are live).
- TSOP34838 pinout taken from the board nets and general Vishay convention, datasheet not opened in this pass.
- IRM-3638T mechanical fit (height, lens direction) in the robot.
- RP2040-Zero header count (23 pins) from the footprint pads; headers may come bundled with the module.
- Second source and lifecycle not checked for the parts.
