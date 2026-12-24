# Rev 2.2: independent re-verification of the Opus-review fixes (24 December 2026)

Boards at `a6f86f4` (branch `rev2.2`): `boards/TA6586/MiniSumo_TA6586.kicad_pcb` and `boards/DRV8874/MiniSumo_DRV8874.kicad_pcb`, compared with `a6f86f4~1`. This was a read-only review. The md5 of both `.kicad_pcb` files and both `.kicad_sch` files was the same before and after (`a0827e11…`, `19d39283…`, `5a0db1f2…`, `2a02980c…`). I did not reuse the fixer's numbers: every value below was measured again from the board files.

Scratch area: `PCB/.work/opus-reverify/`. It holds the scripts `dump.py`, a pcbnew geometry dump that refills the zones in memory and never saves. It also holds `lib.py`, `solve.py`, `coup.py`, `plen.py`, `gaps.py`, `acute.py` and `plot.py`, and the raw `drc-*.json` and `erc-*.json`.

Labels used below:

- **measured:** taken from the board geometry.
- **calculated:** arithmetic on measured values.
- **estimate:** depends on an assumption.

`solve.py` is a multi-layer DC solve on a 0.05 mm grid. It assumes 35 um outer copper, 17.5 um inner copper and 20 um via plating (**estimate**), and it treats the soldered THT pins as equipotential. Load cases:

- TA6586: 6.6 A (both motors stalled plus logic).
- DRV8874: 3.5 A (ITRIP 1.5 A × 2 plus logic).

## Verdict

**The copper design is ready to re-export, with one should-fix that I recommend doing first. Do not order from the current `fab/` files.**

- The TA6586 blocker (B1, the BAT_RAW neck) is fixed. BAT_RAW resistance fell from 1.81 to 0.52 mOhm, and the peak density from 7.8 to 3.3 A/mm at 6.6 A.
- All seven original should-fix items are fixed or acceptably partial.
- ERC is 0 on both boards. DRC shows 0 errors, 0 unconnected and 0 parity issues on both.
- **Process blocker:** the Gerbers, drill, CPL, panel and assembly drawings are stale. Five factory-placed parts have moved:
  - TA6586: **R1 moved 38.8 mm**, and C36 moved 0.3 mm.
  - DRV8874: C19 and C21 moved and were rotated 90°, and C36 moved 0.3 mm.

  An order placed from the current `fab/quote_split` or `fab/assembly` files would put R1 on the old pads.
- **New should-fix (a regression in both boards):** the enlarged B.Cu `BAT_RAW` pour now wraps 155–165° of the **XT30 GND pin (XT30U.2) at 0.20 mm**. This sits on the hand-soldered side, with no fuse. The pour is under mask, so this is not a blocker. It costs one zone-clearance change.

Counts: **1 process blocker (stale fab outputs), 0 design blockers, 1 new should-fix, 3 carried should-fix (DRV S3 dry-fit, S4, S5), 8 improvements, notes.**

## ERC / DRC (own runs on scratch copies)

| Check | TA6586 | DRV8874 |
|---|---|---|
| `kicad-cli sch erc --severity-all` | 0 | 0 |
| `kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones` | 0 errors, 0 unconnected, 0 parity; 23 warnings: 9 lib_footprint_mismatch, 5 silk_overlap, 9 silk_over_copper | 0 / 0 / 0; 21 warnings: 9 lib_footprint_mismatch, 3 silk_overlap, 9 silk_over_copper |

- No dangling track, dangling via, isolated copper or courtyard overlap is reported. Those checks are enabled as warnings or errors in the `.kicad_pro`.
- The rule severities in `.kicad_pro` did not change in this commit. `missing_courtyard` is still ignored, but every footprint now has a courtyard (**measured**).
- The `lib_footprint_mismatch` list does not contain the holes, so the board and the library `Hole_gge830x` agree.

## 1. Original items: status

### TA6586

| Item | Status | Evidence (measured unless noted) |
|---|---|---|
| **B1** BAT_RAW neck XT30U.1 → Q2 source | **Fixed** | See the details below this table. Image: `img/2026-12-24-opus-reverify-TA6586-batraw-density.png` |
| B1 XT30U.1 zone connection | Fixed | BAT_RAW zones on F.Cu and B.Cu are FULL (zone `pad_connection` 2). Before, B.Cu was THT-thermal with 2 spokes |
| S1 hand-solder gaps | Fixed / partial | C40 has moved away from SW1, so its 0.21/0.25/0.36 mm gaps are gone. U15.10 to C18.1 is 0.56 mm (was 0.31; the review asked for about 0.8). SW1.2 to Q2.1 is 0.47 mm and the SW1 leg to Q2.8 is 0.44 mm (partial, limited by the edge rule). No THT-to-SMD gap on B.Cu is below 0.44 mm now |
| S2 START / SDA / SCL detours | Fixed (length) / partial (clearance) | See the route table below this one |
| S2 BAT_IN B.Cu split by SDA/START | Fixed | The narrowest B.Cu BAT_IN section in the corridor is 1.39 mm at y 113.5 (was 0.87). At y 110–112 it is 2.7 mm (was 1.4–2.5) |
| S3 BAT_SYS vias at R4.2 | Fixed | 7 vias (was 3). Solved per-via current at 6.6 A is at most 1.0 A (was 2.6 A) |
| S3 U7.4 ring on In2 | Fixed | In2 BAT_SYS touches 360° of the ring (was 109°) |
| I4 duplicates / acute joints | Fixed | 0 duplicate segments (was 12). No new acute joints: the 2 that remain outside pads (`+5V` 45°, `GND` 20°) are both old |
| I7 silk 0.12 mm | Fixed (per fixer; not re-measured) | silk_over_copper warnings went from 10 to 9. I did not measure the line widths themselves |
| I8 BAT_IN sense track to R1 | Fixed | R1 moved next to TP10. BAT_IN track length is 24.4 mm (was 73.2) |
| Vias touching SMD pads | Fixed except C11.2 | The vias on TP6, TP8 and TP9 are cleared. C11.2 (hand-fitted, 470 uF) still has a via ring that overlaps the pad by 0.15 mm |
| F.Cu BAT_IN strip cut at y 112.7 | Not fixed (accepted) | The F.Cu strip is still cut. It carries little: its 4 vias carry 0.05–0.21 A each. The total BAT_IN Q2→R4 resistance still fell from 3.97 to 1.50 mOhm, and the In2 peak from 3.5 to 1.3 A/mm |

B1 details:

| Measure | Before | After |
|---|---|---|
| BAT_RAW copper layers | B.Cu only | F.Cu and B.Cu |
| Cut at y 113.8 | B 0.94 mm (dead end) + 0.89 mm | F 0.94 + 0.89 mm and B 0.94 + 0.89 mm, with 8 vias of 0.8/0.4 |
| Solved resistance (calculated) | 1.81 mOhm | **0.52 mOhm** (the fixer reported 0.67) |
| Peak density, 99.5th percentile, at 6.6 A | 7.8 A/mm | B.Cu 3.3 A/mm, F.Cu 2.5 A/mm |

In the after state, two of the vias sit inside the 0.9 mm strip (176.0/112.6 and 176.4/113.5). At that line each layer therefore keeps only about 0.5 mm of copper around the 0.4 mm hole. This is already included in the solve and is acceptable.

Route lengths for S2:

| Route | Before | After |
|---|---|---|
| START: START_MODULE.3 → U15.4 | 124.7 mm | 57.7 mm, 1 via |
| SDA: U15.2 → OLED | 150.2 mm | 27.3 mm |
| SDA: U15.2 → INA237 | 106.7 mm | 64.5 mm |
| SCL: U15.3 → INA237 | 79.4 mm | 72.3 mm |

START is still **1.02 mm** from motor copper on F.Cu at (142.5, 114.3). The review asked for at least 2 mm or a guard, so that part is partial. R9/R10 (I2C pull-ups) are still DNP.

### DRV8874

| Item | Status | Evidence |
|---|---|---|
| S1 BAT_RAW neck | Fixed | Same copper as TA6586. 1.81 → 0.51 mOhm; at 3.5 A the peak is 1.75 A/mm (B.Cu) and 1.35 A/mm (F.Cu), was 4.1 A/mm |
| S2 GND via in the BAT_IN corridor | Fixed | The GND vias at (169.76, 114.62) and (169.4, 111.0) are gone. The cut at y 114.5 is F 1.67 mm, B 1.67 mm and In2 2.68 mm (was 0.57 / 0.57 / 1.33 mm on F / B / In2). There are 4 vias at x 169.5 in the strip, carrying about 0.29 A each at 3.5 A. Q2→R4 resistance is 1.16 mOhm (was 2.55) |
| S3 hole courtyards | Fixed | All 4 holes have F.CrtYd and B.CrtYd circles of r = 2.6 mm, on the board and in the library. Nearest courtyards: XT30U/SW1 at 2.66 mm, D1 at 2.75 mm, C36 at 2.83 mm, J_SERVO2 at 2.68 mm |
| S3 C40 against the boss | Fixed | C40 moved to (176.4, 105.4), about 7 mm from the hole |
| S3 XT30 body against the screw head | **Not fixed** (dry-fit item) | The XT30 did not move. The earlier finding stands: the silk nose is 2.16 mm from the hole axis. The XT30 courtyard ends at 2.66 mm, so the new hole courtyards cannot catch this. It still needs a dry-fit with the chosen screw |
| S4 B.Cu GND under U6/U7 | Fixed (smaller than claimed) | See the note below this table |
| S4 DRV8876 BOM/ITRIP decision | Not addressed | This is a schematic/BOM item. R18/R19 are still 2.2k |
| S5 assembly order (hot air first) | Not addressed | It is not in `fab/selfbuild/checklist_DRV8874.md` |
| S6 R1 next to the BAT_IN source | Fixed | R1 is now at (172.5, 102.5) on B.Cu. BAT_IN track length is 37.6 mm (was 101.6). See the improvement about `VBAT_RAW` |
| S7 SERVO_SIG | Fixed | 34.7 mm with 2 vias (was 149.8 mm with 4). No motor or battery copper within 2.5 mm on any layer |
| I1 BIN_R | Fixed | 42.4 mm with 3 vias (was 113.4 mm with 8). Motor copper is at least 2.1 mm away |
| I2 VCP C19/C21 | Fixed | Pin to capacitor is 3.0 mm (was 9.3) |
| I5 duplicates | Fixed | 0 duplicates (was 6). The old 0° fold-backs remain: GND B.Cu (150.85, 99.4) and 3.3V B.Cu (158.79, 100.51), at 2° |
| I6 vias on SMD pads | Fixed | C36.2, D1.1, TP10, R33.1, C38.2 and C13.2 are cleared. Only the intended thermal vias in U6.17/U7.17 remain |
| D1 move against the chassis `d1_relief` | OK, tight | See the note below this table |

S4 note: B.Cu GND connected to the thermal vias is now about 35 mm² per driver (was 4.7 / 4.4 mm²). The review asked for about 6 × 8 = 48 mm². U7 still has 7 thermal vias, not 8 (this predates the fix).

D1 relief note: the board-to-robot mapping is robot x = 195.11 − board x and robot y = board y − 61.99, taken from the four holes. On that mapping:

- In y, the D1 body is 0.46 mm (**calculated**) inside the relief edge at 40.5 mm.
- In x, the pad edge is 0.34 mm inside the relief; this margin is unchanged from before.

## 2. Regressions and side effects of the fix

| # | Finding | Severity |
|---|---|---|
| R1 | See the detail below this table. Images: `img/2026-12-24-opus-reverify-TA6586-xt30-gnd-batraw.png`, `-DRV8874-xt30-gnd-batraw.png` | **Should-fix** |
| R2 | **Fab outputs are stale.** `fab/quote_split/*/assembly/*_CPL_SMD.csv` and `fab/assembly/panel_*` still hold the old positions. Factory parts that moved: TA6586 R1 (171.0, 104.4), now 38.8 mm from its CPL position, and C36 (+0.3 mm). DRV8874 C19 and C21 (−0.4, −1.675 mm, rotation 90° → 180°) and C36 (+0.3 mm). Gerbers, drill, the panel and `fab/selfbuild/assembly_*.pdf` (C40, R1, Q2, D1, C18, J_SERVO2 moved) are also stale | **Blocker for ordering** (re-export) |
| R3 | **PWR_G now runs on F.Cu between the XT30 pins, under the connector body.** On TA6586 it is 0.38 mm from the XT30U.1 BAT_RAW pad; a bridge there fails safe (Q2 stays off). On DRV8874 it is 0.48 mm from the XT30U.2 GND pad. A bridge there holds the gate low, so Q2 is permanently on and **the power switch is bypassed**. The track is under mask and tented, so a bridge is unlikely. Inspect after soldering the XT30, or move the track 0.3 mm towards the pad centre line | Improvement |
| R4 | **In2 signals.** TA6586 has SDA 21.1, SCL 26.1, START 9.0, VBAT_RAW 9.2 and SW_ON 4.6 mm on In2. DRV8874 has SERVO_SIG 27.4, BIN_R 9.9 and SW_ON 4.6 mm. See the detail below this table. Image: `img/2026-12-24-opus-reverify-TA6586-in2-i2c-slot.png` | Note |
| R5 | **The VBAT_RAW divider node is now the long run.** TA6586: 42.4 mm, 3 vias, at least 1.0 mm from motor copper, 0.35 mm from battery copper on B.Cu. DRV8874: 62.0 mm, 5 vias. On F.Cu it passes **0.25 mm from the C20 charge-pump pads (CPH_R/CPL_R) for 4.4 mm** and 0.62 mm from BAT_IN. See the risk discussion below this table. Image: `img/2026-12-24-opus-reverify-DRV8874-vbatraw-chargepump.png` | Improvement |
| R6 | **Parts that moved**, checked for courtyard (DRC 0 errors), hole courtyards and chassis. See the per-part detail below this table | Note |
| R7 | **Geometry hygiene** after the fix: 0 duplicates and no new acute joints on either board. Segments shorter than 0.1 mm: TA6586 137 (was 249), DRV8874 65 (was 118). DRC reports no dangling or unconnected vias and no isolated copper. BAT_RAW via (178.5, 119.2) carries no current in the solve; it is a stitching via between the F and B pours, not dangling | Note |
| R8 | TA6586 In2 BAT_IN is narrower at y 110–112: 3.7 mm (was 4.1–5.6) because of the U7.4 ring change. B.Cu widened from 1.4–2.5 to 2.7 mm at the same place, and the whole path still dropped from 3.97 to 1.50 mOhm | Note |
| R9 | The SW1 frame legs are unconnected metal. They now sit 0.20 mm from BAT_RAW copper on F.Cu as well as B.Cu. `checklist_TA6586.md` says to check frame continuity to BAT_IN/GND only; add BAT_RAW | Improvement (docs) |
| R10 | XT30U.1 is now FULL-connected to the F.Cu and B.Cu BAT_RAW pours, as the review asked. This needs a 60–80 W iron or preheat for the hand joint | Note |

R1 detail: XT30U.2 (the GND pin) now sits 0.20 mm from the B.Cu BAT_RAW pour, measured, along 152° (TA6586) or 163° (DRV8874) of its circumference.

- Before the fix, the nearest copper was BAT_IN, about 70° of the circumference at 0.35 mm.
- On TA6586, F.Cu also has BAT_SYS within 0.25 mm of the pin for 56°.
- The XT30 is hand-soldered on this side with a large iron, and the battery path has no fuse.
- The pour is under mask, so a bridge needs mask damage or misregistration. A short there would put the whole battery across XT30+ and XT30−, before the switch.
- **Fix:** raise the BAT_RAW zone clearance to 0.5 mm, or add a 0.5 mm keep-out ring around XT30U.2 on F.Cu and B.Cu, on both boards. Then rerun the BAT_RAW solve (`solve.py`); the neck is on the other side, so the effect should be negligible.

R4 detail (In2 signals):

- Inner pour islands, measured as filled polygons:
  - In1 GND is still one piece: 2337 mm² on TA6586, 2381 mm² on DRV8874.
  - The main In2 GND piece is still one piece. The secondary In2 GND island shrank from 44.5 to 28.7 mm² (TA6586) and from 40.2 to 25.1 mm² (DRV8874). DRC reports no isolated copper.
- All In2 signal tracks run inside In2 GND, never through BAT_SYS or BAT_IN, and they do not cross the In2 split. SW_ON is the exception: it runs in the power-corner void between the BAT_IN and BAT_RAW vias, with DC only.
- SDA and SCL run side by side on In2 for about 12 mm. They leave a thin slot in In2 GND under the U15 header area, but In1 GND under them is intact.
- Same-layer distance to motor copper: at least 2.1 mm, except TA6586 START (1.02 mm on F.Cu, unchanged).

R5 risk: low.

- U24 is a TS5A3167, which is normally closed, with IN = GND, so it is on whenever 3.3 V is present.
- C31 (100 nF) is therefore across the node through the switch.
- The node impedance is 39k ∥ 10k = 7.96 k. With C31 that gives about a 200 Hz corner (**calculated**).
- Injection from the charge pump through about 0.1–0.2 pF (**estimate**) gives microvolts.
- Two mitigations, each optional:
  - Move the DRV8874 F.Cu VBAT_RAW segment at about (168–170, 103.7) 0.3 mm away from C20.
  - Add a DNP 0603 capacitor footprint on VBAT_RAW at U24.1.

R6 detail:

- **C40 (both boards):** now on B.Cu at (176.6 / 176.4, 105.4), far from SW1 and the hole. The nearest same-net via ring is 0.12 mm away (PWR_G or BAT_IN); this is fine for a hand 0603.
- **C36:** courtyard is 2.83 mm from the NE-top hole.
- **J_SERVO2:** courtyard is 2.68 mm from the hole. The plug at robot y 50.3–52.9 is inside the cover slot (y 49–56.5).
- **DRV8874 D1:** inside `d1_relief` with 0.46 mm (y) and 0.34 mm (x) margin (**calculated**). That is tight against the ±0.2 mm outline tolerance plus print tolerance; widen the relief by 1 mm in y in CAD, which is cheap.
- **DRV8874 C19/C21:** same-net BAT_SYS vias are 0.10–0.18 mm from the pads, which is fine for reflow.
- **Q2:** moved 0.09 mm.
- **TA6586 R1:** on F.Cu next to TP10. It is a factory part, so the CPL must change (R2).

## 3. Open items from the original reviews that were not addressed

| Board | Item | My severity |
|---|---|---|
| DRV8874 | S3 XT30 body against the screw head: dry-fit with the chosen screw (silk nose 2.16 mm from the axis) | Should-fix (mechanical check before ordering) |
| DRV8874 | S4 DRV8876 stand-in: ITRIP resistor (1.0k or 1.2k) and BOM/hand-solder list decision; R18/R19 still 2.2k | Should-fix (BOM) |
| DRV8874 | S5 assembly order (U6/U7 exposed pad by hot air or hot plate before the bottom parts) is not in the checklist | Should-fix (docs) |
| TA6586 | S2 START still 1.02 mm from motor copper; R9/R10 I2C pull-ups still DNP | Improvement |
| TA6586 | I1 buck C32 GND pad 7.6 mm from U18.4 | Improvement |
| TA6586 | I2 INA_INP/INN not routed as a pair | Improvement |
| TA6586 | I3 no 10 uF local VM capacitor per driver (schematic) | Improvement |
| TA6586 / DRV8874 | I5 / I9 no series R or ESD on START, LINE_x, SERVO_SIG (schematic) | Improvement |
| TA6586 | C11.2 via ring overlaps the pad (hand part) | Note |
| DRV8874 | I3 I_MOTOR_R still 0.26 mm from M_R_1 (measured); no IPROPI capacitor footprint | Improvement |
| DRV8874 | I7 buck FB loop and C32 orientation | Improvement |
| DRV8874 | I8 motor wire pads FULL-connected (hard to hand-solder) | Note |
| DRV8874 | U7.17 has 7 thermal vias, not 8 | Note |

## What is needed before the order

1. **Should-fix R1:** increase the BAT_RAW clearance around XT30U.2 to 0.5 mm on both boards, then run DRC.
2. **Re-export** both boards: Gerbers, drill, BOM, and the CPL including the panel CPL with the +100 designators. Rebuild the panel and regenerate the self-build assembly PDFs. Then check the CPL rows for TA6586 R1 and C36, and DRV8874 C19, C21 and C36 against the board.
3. DRV8874: dry-fit the XT30 with the screw, decide the R18/R19 value, and add the U6/U7 hot-air step to the checklist.
4. Optional: R3 (PWR_G between the XT30 pins) and R5 (VBAT_RAW next to C20).

## Not checked

- Gerbers and the panel, since both are stale.
- 3D or STEP fit, apart from the coordinate checks against `build_v22.py` above.
- Thermal and EMC simulation, and any hardware measurement.
- The resistance solve is DC only. It uses estimated plating and copper thickness and models the via drill holes approximately.
- Silk line widths (I7) were not re-measured.
- Datasheets were not re-read. The schematic is unchanged in `a6f86f4`.
