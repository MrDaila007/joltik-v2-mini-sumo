# Rev 2.2: BOM consolidation for top-side SMD assembly at JLCPCB

Status: proposal. No KiCad file or generator was changed. Date: 2026-12-22.

Labels: **live** = read on 2026-12-22 from the JLCPCB parts API, a JLCPCB/LCSC page, or the same-day quote in `fab/quote/PRICE_COMPARISON_2026-12-22.md`. **estimate** = my arithmetic from live numbers, or an assumption.

## 0. Main finding: the assembly tier matters more than the values

Fees (**live**, [JLCPCB assembly price page](https://jlcpcb.com/help/article/pcb-assembly-price), "Last updated on Oct 22, 2026"):

| Fee, USD | Economic | Standard, one side |
|---|---|---|
| Setup | 8.18 | 25.56 (both sides 51.12) |
| Stencil | 1.53 | 8.21 (both sides 16.42) |
| Feeder loading | 3.07 per Extended type | 1.53 per type, **Basic included** |

- The 22 Dec quotes agree: feeder lines were 38.75 = 25 x 1.55, 40.30 = 26 x 1.55, 29.45 = 19 x 1.55 (**live**). The site charged 1.55, the help page says 1.53.
- Economic: Basic parts have no loading fee. Preferred Extended parts are exempt too ([PCB assembly FAQs](https://jlcpcb.com/help/article/PCB-assembly-faqs), **live**). The local skill `.claude/skills/jlcpcb/SKILL.md` gives 3 USD per Extended part and does not describe the Standard per-type fee.
- So merging two Basic values saves 0 in Economic and 1.53 per order in Standard.

Economic requirements (**live**, [capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) and [LCSC table](https://www.lcsc.com/pcba/capabilities)): one side; 2 to 50 pcs; single PCB or mouse-bite panel (no V-cut); 4 layers only with **green** mask, HASL (ENIG also at 1.6 mm); standard stackup.

Rev 2.2 must therefore have: all placed parts on top, **green mask instead of white** (owner approval; changes `docs/fabrication-rules.md`), no V-cut. Green being the reason the quote greyed out Economic is an **estimate** from the table. Also check on the live form: Economic may add its own tooling holes (community report, unverified), and whether any part is refused as Standard-only (the parts API showed no such flag).

## 1. Current SMD part types (placed by JLCPCB)

DNP (C14, R9, R10) and HAND parts are excluded. All rows **live**. "Preferred" means Preferred Extended; none of the current parts is one.

| LCSC | Value | Footprint | Type | Stock | USD @min | TA6586 refs (qty) | DRV8874 refs (qty) |
|---|---|---|---|---|---|---|---|
| C3445246 | 470uF 25V | CP_Elec_10x10.5 | Extended | 54119 | 0.1686 | C11 C13 (2) | C11 C13 (2) |
| C14663 | 100nF 50V | C_0603_1608Metric | Basic | 36320661 | 0.0044 | C33 C34 C37 C38 C39 (5) | C33 C34 C37 C38 C39 (5) |
| C49678 | 100nF | C_0805_2012Metric | Basic | 13143173 | 0.0189 | C9 C10 C15 C16 C17 C18 C26 C27 C28 C29 C31 (11) | C9 C10 C15 C16 C17 C19 C21 C22 C26 C27 C28 C29 C31 (13) |
| C28323 | 1uF | C_0805_2012Metric | Basic | 3775994 | 0.021 | C30 (1) | C30 (1) |
| C107147 | 22nF | C_0805_2012Metric | Extended | 224567 | 0.0042 | - | C18 C20 (2) |
| C5449000 | 10uF 50V | C_1206_3216Metric | Extended | 194746 | 0.0858 | C32 (1) | C32 (1) |
| C12891 | 22uF 25V | C_1206_3216Metric | Basic | 2262538 | 0.08 | C35 C36 (2) | C35 C36 (2) |
| C188412 | SMBJ15A | D_SMB | Extended | 52367 | 0.0406 | - | D1 (1) |
| C54620127 | 4.7uH | L_APV_PNR4020 | Extended | 31562 | 0.0761 | L1 (1) | L1 (1) |
| C21189 | 0 | R_0603_1608Metric | Basic | 19744427 | 0.002 | R16 (1) | R16 (1) |
| C22775 | 100R | R_0603_1608Metric | Basic | 12305785 | 0.0016 | R30 (1) | R30 (1) |
| C25803 | 100k | R_0603_1608Metric | Basic | 17349726 | 0.002 | R23 (1) | - |
| C22859 | 10R | R_0603_1608Metric | Basic | 4982429 | 0.0013 | R5 R6 (2) | R5 R6 (2) |
| C25804 | 10k | R_0603_1608Metric | Basic | 46251668 | 0.0017 | R3 R18 R19 R20 R21 R22 R24 (7) | R3 R21 R22 R23 (4) |
| C22790 | 12k | R_0603_1608Metric | Basic | 1438831 | 0.0015 | - | R20 (1) |
| C4190 | 2.2k | R_0603_1608Metric | Basic | 4546595 | 0.0015 | - | R18 R19 (2) |
| C23153 | 39k | R_0603_1608Metric | Basic | 914841 | 0.0017 | R1 (1) | R1 (1) |
| C17414 | 10k | R_0805_2012Metric | Basic | 36595293 | 0.0031 | R2 R8 (2) | R2 R8 (2) |
| C728306 | 2m | R_2512_6332Metric | Extended | 27821 | 0.1665 | R4 (1) | R4 (1) |
| C81464 | MMBT3904 | SOT-23 | Extended | 1016924 | 0.0162 | Q1 (1) | - |
| C7394021 | SN74LVC1G17 | SOT-23-5 | Extended | 43309 | 0.0622 | U16 U20 U21 U22 U23 (5) | U16 U20 U21 U22 U23 (5) |
| C128416 | TS5A3167DBVR | SOT-23-5 | Extended | 5785 | 0.3624 | U24 (1) | U24 (1) |
| C49234124 | KEY0 | SW_SMD_Hanxia_HX-3x4x2-2P_4.0x3.0mm_H2.0mm | Extended | 246593 | 0.0253 | KEY1 KEY3 (2) | KEY1 KEY3 (2) |
| C2071056 | AP63205WU-7 | TSOT-23-6 | Extended | 17267 | 0.4607 | U18 (1) | U18 (1) |
| C90755 | SN74LV4T125 | TSSOP-14_4.4x5mm_P0.65mm | Extended | 926 | 0.6903 | U17 (1) | - |
| C2864837 | INA237AIDGSR | VSSOP-10_3x3mm_P0.5mm_TI_DGS0010A | Extended | 10791 | 1.846 | U19 (1) | U19 (1) |

Current counts with everything on top (**estimate** from the BOMs; the Standard line counts match the live quote):

| Board | Types | Basic | Extended |
|---|---|---|---|
| TA6586 | 22 | 11 | 11 |
| DRV8874 (U6/U7 not placed) | 23 | 12 | 11 |
| Panel of both | 26 | 13 | 13 |

## 2. Proposed changes

### 2a. Drop-in (same footprint), recommended

| Refs | Old -> new | Why it is electrically OK | Footprint | Saves |
|---|---|---|---|---|
| C32 (both) | C5449000 CCTC 10uF 50V X7R -> **C13585** Samsung CL31A106KBHNNNE 10uF 50V X5R, Basic | Same value and voltage. Rail is 8.4 V (2S) or 12.6 V (3S), 25 % of rating. AP63205 datasheet section 11 "Input Capacitor" calls a low-ESR ceramic above 10 uF sufficient for most applications; the value (10 uF, plus 100 nF and the bulk cans) does not change. X5R is rated to 85 C | same 1206 | 1 Extended |
| C18, C20 (DRV) | C107147 22nF 0805 -> **C1729** CL21B223KBANNNC 22nF 50V X7R 0805, Basic | DRV8874 datasheet: CPH-CPL needs X5R/X7R 22 nF VM-rated; 50 V covers 12.6 V | same | 1 Extended |
| D1 (DRV) | C188412 -> **C19077569** hongjiacheng SMBJ15A, Preferred, stock 37794 | Listing gives the same 15 V stand-off, 18.5 V breakdown, 24.4 V clamp, 600 W, unidirectional. Different maker, datasheet **not read** | same SMB | 1 Extended |
| Q1 (TA) | C81464 onsemi MMBT3904LT1G -> **C20526** JSCJ MMBT3904 (hFE 100-300), Basic | Q1 is a logic inverter on MOTOR_OE_N with 10k base resistor; load is one 10k pull-up, far inside any hFE. Different maker | same SOT-23 | 1 Extended |

The generator has `lcsc="C89632"` for C32 while the BOM has C5449000: set C13585 in both places.

### 2b. Value and package merges (footprint changes, no behaviour change)

Worth doing only because Rev 2.2 is re-laid out anyway. Economic saving is 0; Standard saving is 1.53 each per order.

| Refs | Old -> new | Why OK | Footprint |
|---|---|---|---|
| All 0805 100nF (C9, C10, C15-C18, C26-C29, C31; DRV also C19, C21, C22) | C49678 0805 -> **C14663** 0603 50V X7R | Same 50 V X7R. Highest voltage across any of them is VM, 12.6 V. DRV8874: VM bypass 0.1 uF VM-rated, VCP 100 nF 16 V (the voltage across VCP-VM is within 7 V, DS abs max) | 0805 -> 0603 |
| R2, R8 | C17414 10k 0805 -> **C25804** 10k 0603 | Pull-ups to 3.3 V, about 1 mW | 0805 -> 0603 |

Not merged on purpose:

- **R5, R6 10R**: keep. INA237 datasheet 8.1.4 says 10 ohm in series with each input protects against dV/dt overstress and filter resistors must not exceed 100 ohm. Basic anyway.
- **R30 100R, R1 39k, R20 12k, R18/R19 2.2k**: all Basic. Changing values would change the VBAT scale or the DRV8874 current limit for no fee saving in Economic.
- **1uF C30**: Basic. 0603 Basic C15849 exists if space is short; it replaces one Basic with another.
- **C34 (AP63205 BST-SW 100 nF)**: already C14663. EN is tied to VIN, which the datasheet allows.

### 2c. Changes that alter behaviour, mechanics or hand work: owner approval needed

| Change | Effect | Saving per order |
|---|---|---|
| Green mask | Looks; needed for Economic | Economic instead of Standard |
| KEY1, KEY3: C49234124 -> **C318884** XKB TS-1187A-B-A-B, Basic (stock 661923, **live**) | Different switch: 5.1 x 5.1 mm, 4 pads instead of 4 x 3 mm 2 pads. New footprint, check space and pin pairing on the datasheet (**not read**) | 3.07 |
| Do not place C11, C13; solder by hand | Same circuit; two 10 mm cans per board by iron or hot plate. See section 4 | about 3.07 |
| R16 (0R) -> copper track | Removes the option to open the SEN_FC_OUT link | 0 (Economic), 1.53 (Standard) |
| Remove U24 TS5A3167 and link VBAT_RAW to VBAT | **Not recommended.** With the RP2040 unpowered and the battery connected, the divider would feed about 0.25 mA into the ADC pin (**estimate**) | 3.07 |
| DRV8874 -> DRV8876 on U6/U7, R18/R19 2.2k -> 1.2k (C22765, Basic) | Higher RDS(on) (700 vs 200 mOhm), 3.5 A instead of 6 A peak. See `fab/selfbuild/DRV8874_sourcing.md` | section 4 |

## 3. Extended parts that stay

Searched the JLCPCB parts API with the Basic filter and the Preferred filter (**live**, keyword search, so "none found" is not proof of absence).

| Part | Stock | Basic or Preferred equivalent |
|---|---|---|
| U19 INA237AIDGSR C2864837 | 10791 | none found |
| U18 AP63205WU-7 C2071056 | 17267 | No TSOT-23-6 buck. Preferred TPS54331DR C9865 / Basic TPS5430DDAR C9864 are SOIC-8 adjustable and need a new power stage: not worth 3.07 |
| U24 TS5A3167DBVR C128416 | 5785 | none found |
| U16, U20-U23 SN74LVC1G17 (UMW) C7394021 | 43309 | none found. Basic 74HC14 C5605 inverts and is not 5 V tolerant at 3.3 V supply: rejected |
| U17 SN74LV4T125PWR C90755 (TA only) | **926, low** | none found |
| L1 PNR4020-4R7M C54620127 | 31562 | none found (only small signal inductors) |
| R4 2 mOhm 2512 C728306 | 27821 | none found |
| C11, C13 470uF 25V C3445246 | 54119 | none found. C87858 is rated 10 V: not usable |
| KEY1, KEY3 C49234124 | 246593 | Basic C318884, different footprint (2c) |
| U6, U7 DRV8874PWPR C1855818 | **0** | none. DRV8876PWPR C575551, Extended, 16341, 0.7277 USD |

## 4. What not to let JLCPCB place

Parts prices are **live**, sums are **estimate**, for an order of 2 assembled boards, Economic.

| Part | Placed by JLCPCB | Hand | Verdict |
|---|---|---|---|
| 470uF x 2 per board | 3.07 + 4 x 0.17 = 3.74 | LCSC buy of 5 pcs = 0.86 (`purchase_LCSC.csv`), plus shipping if no LCSC order is made anyway | Hand saves about 2.9 per order. Do it only if an LCSC/local order for the through-hole parts happens anyway. Cans are SMD, so this bends the "solder only THT and modules" wish |
| KEY x 2 per board | 3.07 + 4 x 0.03 = 3.17 | about 0.51 for 20 pcs | Same logic. Better: switch to Basic C318884 (about 0.08 and no fee) |
| DRV8874PWPR | not possible, stock 0 | buy later, solder exposed pad on the hot plate | - |
| DRV8876PWPR x 2 per board | 3.07 + 4 x 0.73 = 5.98 | 6 pcs = 4.42 from LCSC, no fee | Difference is small (1.56) and JLCPCB solders the exposed pad better |

**Decision for U6/U7:** the owner said the DRV8874 board exists to try the DRV8874. So leave U6/U7 unplaced, keep R18/R19 = 2.2k, and solder a real DRV8874 when it is back (DigiKey dates conflict, see the sourcing note). If a working DRV8874 board is wanted now, let JLCPCB place DRV8876 with R18/R19 = 1.2k (C22765); this is the owner's choice. With DRV8874 fitted to a 1.0k board the limit would be about 3.3 A (**estimate**, 1.5 V / (1k x 450 uA/A)).

## 5. Result

"A" = 2a + 2b. "B" = A + KEY to C318884 + 470uF by hand. Feeder fees = 3.07 x Extended (Preferred is free). All **estimate** from live fees. Types/Basic/Preferred/Extended count SMD lines placed by JLCPCB; The 2b merges (100nF and 10k) are included in A and B.

| Board | Case | Types | Basic | Pref. | Extended | Economic feeders | Economic setup + stencil + feeders | Standard top: setup + stencil + feeders (1.53 x types) |
|---|---|---|---|---|---|---|---|---|
| TA6586 | today, top only | 22 | 11 | 0 | 11 | 33.77 | 43.48 | 67.43 |
| TA6586 | A | 20 | 11 | 0 | 9 | 27.63 | **37.34** | 64.37 |
| TA6586 | B | 19 | 12 | 0 | 7 | 21.49 | 31.20 | 62.84 |
| DRV8874, U6/U7 by hand | today, top only | 23 | 12 | 0 | 11 | 33.77 | 43.48 | 68.96 |
| DRV8874, U6/U7 by hand | A | 21 | 12 | 1 | 8 | 24.56 | **34.27** | 65.90 |
| DRV8874, U6/U7 by hand | B | 20 | 13 | 1 | 6 | 18.42 | 28.13 | 64.37 |
| DRV8876 placed | A | 22 | 12 | 1 | 9 | 27.63 | 37.34 | 67.43 |
| DRV8876 placed | B | 21 | 13 | 1 | 7 | 21.49 | 31.20 | 65.90 |
| Panel of both, U6/U7 by hand | A | 24 | 14 | 1 | 9 | 27.63 | 37.34 | 70.49 |
| Panel of both, U6/U7 by hand | B | 23 | 15 | 1 | 7 | 21.49 | 31.20 | 68.96 |
| Panel, DRV8876 placed | A | 25 | 14 | 1 | 10 | 30.70 | 40.41 | 72.02 |

Fees only: no PCB, parts, SMT joints or shipping.

Two separate orders against one panel (A, U6/U7 by hand, **estimate**):

- Two Economic orders: 37.34 + 34.27 = 71.61 in fees, plus 2 x 18.10 bare PCB = 36.20 (**live**, white mask; green not quoted). Total 107.81.
- One two-design panel: 37.34 in fees plus 56.14 bare PCB (**live**, white, V-cut settings). Total 93.48. This holds only if JLCPCB accepts a two-design mouse-bite panel in Economic (**not checked**).
- Only TA6586 (or only DRV8874) assembled: 37.34 + 18.10 = 55.44 (TA6586) or 34.27 + 18.10 = 52.37 (DRV8874).

Next step: upload a top-only, green, single-board set to the live quote and confirm Economic is selectable before doing the layout.

## Not checked

Datasheets of the new candidate parts (C13585, C1729, C19077569, C20526, C318884, C14663); second sources and lifecycle; whether the moved parts fit on the top side; the live Economic quote itself; DC bias of the MLCCs.

## Owner decisions (2026-12-22, 02:47)

- Solder mask GREEN (for JLCPCB Economic, 4 layers), silkscreen white. Assembly: Economic, top side only.
- DRV8874 board: U6/U7 not placed by JLCPCB; owner hand-solders (DRV8874 when available, DRV8876 + R18/R19 1.2k as stand-in).
- KEY switches -> Basic C318884 (new footprint); 470 uF cans C11/C13 hand-soldered (not in JLCPCB BOM); value/package consolidation as proposed (all 100 nF -> C14663 0603, R2/R8 -> 0603 10k, C32 -> C13585, C18/C20 -> C1729, D1 -> C19077569, Q1 -> C20526).
- Coordinator decisions from the one-side study: no SMD under the RP2040-Zero (mounting not confirmed; keep-out). TA6586 C9/C10 (motor-supply decoupling at the DIP driver pins) stay on the bottom as owner hand-soldered parts, so the decoupling distance does not get worse; all other SMD go to the top.

## Scope change (owner, 2026-12-22, 02:48)

Only the ICs move to the top: TA6586 U16, U17, U20-U23; DRV8874 U16, U20-U24. All passives, Q1 (TA6586) and D1 (DRV8874) stay on the bottom and are hand-soldered by the owner; JLCPCB assembles the top side only (assembly scripts: bottom side = hand). Bottom decoupling caps stay under/near their ICs, connected through vias. This replaces the coordinator's "all SMD to top" plan; C9/C10 need no special marking.
