# LCSC / JLCPCB alternatives for zero-stock BOM parts (finding F2)

Checked 2026-12-21. Status of every row below: PROPOSED (not applied). lcsc_picks.csv, boards, schematics, make_assembly.py are NOT changed.
Sources: LCSC live JSON `https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=Cxxxx` (the data behind the product page), JLCPCB parts-library JSON (`jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList`, keyword search), DigiKey / TI product pages via WebFetch.
Note: the LCSC HTML page for C89632 shows "1,110,630 in stock" in its FAQ text. That is stale static text. The live JSON says 0. Trust the JSON.

## 1. C89632 - Samsung CL31B106KBHNNNE, 10 uF 50 V X7R 1206 (refs C32, C132 only; 2 pcs per panel)

| Where | Stock | Class | Source |
|---|---|---|---|
| LCSC C89632 | 0 (confirmed; min buy 5, $0.1426 @5) | n/a | https://www.lcsc.com/product-detail/C89632.html (JSON endpoint above) |
| JLCPCB parts library C89632 | 186,894 | Extended (expand) | https://jlcpcb.com/partdetail/C89632 + library JSON |

Conclusion: JLCPCB assembly can still use C89632 as-is (186,894 in the JLC library, Extended, so the extended-part fee applies). LCSC retail is 0, so it cannot be bought from LCSC for hand assembly or for other fabs (PCBWay/Elecrow). Lifecycle: not stated on either page (UNVERIFIED).
Part-library JLC stock can differ from LCSC stock; re-check it on the order page before paying.

Drop-in alternatives (all 1206, 10 uF, 50 V, X7R, +/-10%, LCSC live stock via JSON; all Extended on JLCPCB library 'expand'):

| LCSC | MPN | Mfr | LCSC stock | JLC stock | LCSC price | Note |
|---|---|---|---|---|---|---|
| C5449000 | TCC1206X7R106K500HT | CCTC | 162,120 | 194,958 | $0.0866 @5 | best stock/price; second-tier brand |
| C6119989 | CGA1206X7R106K500NT | HRE | 13,175 | 13,179 | $0.1119 @5 | consumer grade |
| C49326770 | 1206X7R106K500NT | AIDE | 7,345 | 7,597 | $0.1453 @5 | |
| C531431 | CGA5L1X7R1H106KT0Y0N | TDK | 21,649 | 21,649 | $0.7097 @1 | name brand, expensive |
| C694197 | C3216X7R1H106KT0A0E | TDK | 1,418 | 2,881 | $0.5343 @1 | name brand, low stock |

Basic/Extended: JLC library flag is 'expand' (= Extended) for all rows (no Basic 10 uF 50 V 1206 found in the search). Page-stated MPN/package/value match for each row (X7R, 1206, 10 uF, 50 V from the JLC library description). Datasheets for the alternatives were NOT read: confirm the 1206 height (<=1.6 mm; the TDK "160" thickness code is 1.6 mm per my memory, UNVERIFIED) against the footprint and the rated-voltage derating.
DC-bias note (general X7R behavior, not from these datasheets): a 10 uF 50 V X7R 1206 loses roughly 50-70% of capacitance at high DC bias, so at 12-13 V on C32/C132 expect roughly 4-6 uF effective. The same applies to the original Samsung part, so any of the alternatives is electrically equivalent for the application. Compare the manufacturer DC-bias curves if the value matters (UNVERIFIED for each part).
Recommended: C5449000 (CCTC), or C531431 (TDK) if a name brand is required.

## 2. C1855818 - TI DRV8874PWPR, HTSSOP-16-EP (PWP0016J) (U6/U7 = U106/U107; 2 pcs per panel)

| Where | Stock | Price | Class | Source |
|---|---|---|---|---|
| LCSC C1855818 | 0 (confirmed, price list $5.7791 @1 shown but not buyable) | - | n/a | https://www.lcsc.com/product-detail/C1855818.html (JSON endpoint) |
| JLCPCB library C1855818 | 0 | - | Extended (expand) | https://jlcpcb.com/partdetail/C1855818 + library JSON |
| LCSC C22448174 DRV8874QPWPRQ1 (HTSSOP-16) | 0 | $5.0186 @1 | | LCSC JSON |
| LCSC C3681404 DRV8874QPWPRQ1 | UNVERIFIED (detail JSON empty); JLC library stock 0 | | | JLC library JSON |
| JLCPCB C9900091572 "DRV8874-Q1" (JLCPCB Assembly, TSSOP-16) | 0 | | not the same part, ignore | JLC library JSON |
| DigiKey DRV8874PWPR (296-DRV8874PWPRCT-ND) | 0; incoming 2,715 on 2027-02-22 and 285 on 2027-03-01; lead time 26 weeks | $3.85 @1, $2.903 @10, $2.406 @100; reel 3,000 @ $2.0697 | | https://www.digikey.com/en/products/detail/texas-instruments/DRV8874PWPR/11502339 |
| DigiKey DRV8874QPWPRQ1 | 0; incoming 3,000 on 2027-08-12; lead time 26 weeks | $4.53 @1, $3.438 @10 | | https://www.digikey.com/en/products/detail/texas-instruments/DRV8874QPWPRQ1/15856894 |
| TI store DRV8874PWPR | "Not available", price not shown | - | | https://www.ti.com/product/DRV8874/part-details/DRV8874PWPR |
| Mouser 595-DRV8874PWPR | UNVERIFIED (live page timed out). Search-engine snippets only, stale: 138 / 348 / 68 pcs, 12,000 on order 2026-07-16 (date already passed) | ~$3.48 @1 (snippet) | | https://www.mouser.com/ProductDetail/Texas-Instruments/DRV8874PWPR?qs=mAH9sUMRCtvh%2FSU15ywmDA%3D%3D |
| Arrow, Octopart | UNVERIFIED (timeout / HTTP 403) | | | |

Lifecycle: ACTIVE, Production (TI product page and datasheet orderable table, https://www.ti.com/product/DRV8874). The shortage is supply, not EOL.
Datasheet read (https://www.ti.com/lit/ds/symlink/drv8874.pdf, SLVSF66A): the orderable table lists DRV8874PWPR and DRV8874PWPRG4 (and .A suffix entries), all HTSSOP (PWP) 16, 3000 T&R, marking 8874, -40 to 125 C. Pins match PWP: EN/IN1=1, PH/IN2=2, nSLEEP=3, nFAULT=4, IPROPI=6, IMODE=7, OUT1=8, PGND=9, OUT2=10, CPH=13, CPL=14, GND=15, PMODE=16 (pins 5, 11, 12 not listed in the lines I extracted; they are the supply/VREF pins, check the PDF).
- DRV8874PWPRG4: same datasheet, same package, so a drop-in. No LCSC number found for it (UNVERIFIED, no stock source found).
- DRV8874QPWPRQ1 (Q1 automotive): same HTSSOP-16 PWP package and the TI product page lists it under DRV8874, but the main datasheet points to a separate DRV8874-Q1 document and I did NOT read it. Pin-compatibility is therefore UNVERIFIED. Verify the Q1 datasheet pin table before using it. It is also out of stock everywhere checked.

Where to buy: nowhere with confirmed stock today.
- Confirmed 0 at LCSC, JLCPCB, DigiKey, TI store. Earliest confirmed supply: DigiKey incoming 2,715 pcs on 2027-02-22 (backorder possible).
- Mouser might have a few pieces (UNVERIFIED, stale snippets). Check the live page. For 4 pcs (2 panels) a small Mouser stock would be enough.
- Consigned (customer-supplied) assembly is the realistic route if the build cannot wait: buy 4+ (plus spares) from Mouser/DigiKey and ship them to the assembler. JLCPCB does support consigned parts, but only with the full turnkey/consigned workflow and extra handling (rules not re-read here; check the current JLCPCB consigned-parts page). Alternative: assemble U106/U107 by hand (HTSSOP-16 with exposed pad, needs hot air plus paste) after the rest is assembled, leaving them DNP in the JLC BOM.
- A different driver is NOT acceptable (per instruction); none proposed.

## Proposed rows (PROPOSED, not applied)

```
value,footprint,designators,lcsc,mpn,basic_or_extended,stock_seen,source_url,status
10uF 50V X7R,C_1206_3216Metric,"C32,C132",C5449000,CCTC TCC1206X7R106K500HT,Extended,162120 (LCSC) / 194958 (JLC),https://www.lcsc.com/product-detail/C5449000.html ; https://jlcpcb.com/partdetail/C5449000,PROPOSED
10uF 50V X7R,C_1206_3216Metric,"C32,C132",C531431,TDK CGA5L1X7R1H106KT0Y0N,Extended,21649 (LCSC) / 21649 (JLC),https://www.lcsc.com/product-detail/C531431.html ; https://jlcpcb.com/partdetail/C531431,PROPOSED
DRV8874PWPR,HTSSOP-16-1EP_TI_PWP0016J,"U106,U107",,TI DRV8874PWPR,n/a,0 at LCSC/JLC/DigiKey/TI; Mouser UNVERIFIED,https://www.digikey.com/en/products/detail/texas-instruments/DRV8874PWPR/11502339,PROPOSED consigned or hand-solder; no LCSC alternative
```
