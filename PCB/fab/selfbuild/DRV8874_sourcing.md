# DRV8874 sourcing for the self-build (U6, U7; 2 boards = 4 pcs + 1-2 spares)

Checked 2026-12-22. Nothing was ordered. All prices are USD, excluding VAT, shipping to Poland and customs.

Source labels: **live** = distributor or TI record fetched today; **aggregator** = findchips.com fetched today; **snippet** = web-search summary of a distributor page, undated, possibly months old. Snippets are leads, not stock figures. DigiKey, Mouser, Farnell, TME and Arrow blocked or did not answer direct requests.

## Recommendation

**Cheapest in-stock drop-in with no layout change: DRV8876PWPR, LCSC C575551** (16346 pcs, live). 6 pcs = about 4.42 USD. Change **R18 and R19 from 2.2k to 1.0k** (0603WAF1001T5E, LCSC C21190, 7249900 pcs, live, 100 pcs = 0.15 USD). No copper, footprint, stencil or firmware change.

The cost is higher resistance: 700 mOhm against 200 mOhm, so more heat and less motor voltage (see below). It does not test the DRV8874 itself. To try the DRV8874, re-check DigiKey for the restock (see table); the same board takes either chip, only R18/R19 differ.

## Stock and price

| Part | Distributor | Stock | Unit price | Lead time / restock | Source |
|---|---|---|---|---|---|
| DRV8874PWPR | LCSC C1855818 | 0 | 5.78 @1, 5.48 @10 | unknown | live |
| DRV8874PWPR | TI store | out of stock | not shown | not shown | live |
| DRV8874PWPR | TME | 0 | 2.48 @1, 2.23 @10 | unknown | aggregator |
| DRV8874PWPR | DigiKey | 0 | not read | 3000 expected 2027-01-11; an earlier check of this project said 2027-02-22 | snippet, conflicting |
| DRV8874PWPR | Mouser | 138 or 3918 (conflicting) | not read | 6 weeks | snippet, stale |
| DRV8874PWPR | Farnell, Arrow | unverified | unverified | unverified | no record found |
| DRV8874QPWPRQ1 | LCSC C22448174 | 0 | 5.02 @1 | unknown | live |
| DRV8874QPWPRQ1 | TI store | out of stock | not shown | not shown | live |
| DRV8874QPWPRQ1 | DigiKey | 0 | EUR 3.42 | 3000 expected 2027-01-12; 16 weeks standard | snippet |
| DRV8874QPWPRQ1 | Mouser | 50 | 4.00 @1 | unknown | snippet |
| DRV8874QPWPRQ1 | TME, Farnell, Arrow | unverified | unverified | unverified | no record found |
| **DRV8876PWPR** | **LCSC C575551** | **16346** | **0.74 @1, 0.62 @10** | in stock | live |
| DRV8876PWPR | TI store | out of stock | not shown | not shown | live |
| DRV8876PWPR | DigiKey | about 2000 to 5700 (conflicting) | 1.95 @1 | unknown | snippet |
| DRV8876PWPR | Mouser | 447 or 2556 (conflicting) | 1.92 @1 | unknown | snippet |
| DRV8876PWPR | TME, Farnell, Arrow | unverified | unverified | unverified | no record found |
| DRV8876QPWPRQ1 | LCSC C2860987 | 35 | 5.65 @1, 5.06 @10 | in stock | live |
| DRV8876QPWPRQ1 | TI store | out of stock | not shown | not shown | live |
| DRV8876QPWPRQ1 | DigiKey, Mouser, TME, Farnell, Arrow | unverified | unverified | unverified | not checked |

A search summary said Mouser marks DRV8876PWPR "end of life". TI's page today says ACTIVE; only the DRV8876PWPT reel variant is obsolete. Treat the Mouser flag as unverified.

**AliExpress and brokers.** Search found no AliExpress listing I could verify; Alibaba and broker offers exist (some at 0.30 to 0.80 USD). These are not authorized channels. The risk is relabelled, used or different silicon, which matters here because a DRV8876 die sold as DRV8874 has the same pinout and would run with a different current limit. If bought that way, check the limit on the bench: with R18/R19 = 2.2k the trip is about 1.5 A for a real DRV8874 and about 0.68 A for a DRV8876.

## Compatibility with our wiring

From `boards/DRV8874/nets.json`, U6 and U7:

| Pin | Name | Our net | Meaning |
|---|---|---|---|
| 1, 2 | EN/IN1, PH/IN2 | AIN, BIN from RP2040 | inputs |
| 3 | nSLEEP | MOTOR_EN, R23 pull-down | GP27 enable |
| 4 | nFAULT | MOTOR_FAULT_N, R22 pull-up | fault |
| 5 | VREF | R20 12k / R21 10k from 3.3 V, C22 | 1.50 V |
| 6 | IPROPI | R18 (U6), R19 (U7) 2.2k, test points TP1, TP2 | not read by the MCU |
| 7 | IMODE | GND | level 1: fixed off-time, automatic retry |
| 16 | PMODE | 3.3 V | **PWM (IN1/IN2) mode** |

DRV8874, DRV8876 and their -Q1 versions have the same PWP pin table, PMODE table and IMODE table. Datasheet pages: pins p.3, PMODE p.10-11, current regulation and IMODE p.12-13, electrical characteristics p.5-6.

| | DRV8874 | DRV8874-Q1 | DRV8876 | DRV8876-Q1 |
|---|---|---|---|---|
| Peak current | 6 A | 6 A (same OCP) | 3.5 A | 3.5 A (same OCP) |
| OCP minimum | 6 A | 6 A | 3.5 A | 3.5 A |
| RDS(on) high + low, typ 25 C | 200 mOhm | 200 mOhm (family statement) | 700 mOhm | 700 mOhm (family statement) |
| AIPROPI | 450 uA/A | 450 uA/A | 1000 uA/A | 1000 uA/A |
| ITRIP with R18/R19 = 2.2k | 1.52 A | 1.52 A | **0.68 A** | 0.68 A |
| R18, R19 for about 1.5 A | 2.2k (no change) | 2.2k | **1.0k** | 1.0k |
| R20, R21, R22, R23 | no change | no change | no change | no change |
| C18-C21 (22 nF, 100 nF) | no change | no change | no change | no change (family statement) |
| Exposed pad, max | 2.46 x 3.55 (PWP0016J, p.39) | PWP0016J | 3.3 x 3.3 (PWP0016A, p.45) | PWP0016A |

ITRIP = VREF / (R x AIPROPI).

**Footprint check for DRV8876.** Body, pitch and lead span match PWP0016J. The footprint has 3.4 x 5.0 mm copper (all GND) with a 2.46 x 3.55 mm mask and paste opening. A 3.3 mm wide device pad overhangs that opening by about 0.4 mm per side onto masked GND copper. It solders without a layout change; thermal contact area is slightly smaller than the chip's pad.

**Heat at a 1.5 A stall (estimate, not measured).** DRV8876: 1.5^2 x 0.7 = 1.6 W per driver, about 70 K rise at the datasheet RthJA of 44.3 C/W (p.5), more once RDS(on) rises with temperature. DRV8874: about 0.45 W. Voltage lost in the bridge: about 1.05 V against 0.3 V. If the DRV8876 runs too hot, fit 1.2k in R18/R19 (1.25 A limit).

**Not an option:** DRV8876NPWPR has the same package but pins 5 and 6 are reserved and it has no current regulation (datasheet p.3). DRV8877 and DRV8874H datasheet URLs returned 404 on ti.com. No pin-compatible part from another manufacturer was searched for.

## Datasheets (ti.com/lit/ds/symlink/)

- https://www.ti.com/lit/ds/symlink/drv8874.pdf (SLVSF66A)
- https://www.ti.com/lit/ds/symlink/drv8876.pdf (SLVSDS7B)
- https://www.ti.com/lit/ds/symlink/drv8874-q1.pdf (SLVSF67B)
- https://www.ti.com/lit/ds/symlink/drv8876-q1.pdf (SLVSDS6B)
- https://www.ti.com/lit/ds/symlink/drv8876n.pdf (SLVSFE6A)

## BOM lines if DRV8876 is chosen

| Ref | Qty (2 boards) | Manufacturer | MPN | Footprint | LCSC |
|---|---|---|---|---|---|
| U6, U7 | 4 + 2 spare | TI | DRV8876PWPR | MiniSumo_Motor:HTSSOP-16-1EP_TI_PWP0016J | C575551 |
| R18, R19 | 4 (MOQ 100) | UNI-ROYAL | 0603WAF1001T5E (1.0k) | Resistor_SMD:R_0603_1608Metric | C21190 |

The KiCad files, `purchase_LCSC.csv` and the checklists still show DRV8874 and 2.2k.

## Update 2026-12-24: R18/R19 = 1.2k with DRV8876 (owner decision)

The thermal model (`PCB/reports/review/2026-12-24-drv-thermal-experiment.md`, calculated) shows DRV8876 at 1.5 A with both motors stalled reaches thermal shutdown after about 40-85 s; more vias or copper under the drivers buy only 2-10 C. Owner decision: fit R18/R19 = **1.2k** (UNI-ROYAL 0603WAF1201T5E, LCSC C22765, Basic) with DRV8876, giving ITRIP about 1.25 A (below 140 C for 3 min in the model). The 1.0k values above are superseded. Return to 2.2k when DRV8874 is fitted.
