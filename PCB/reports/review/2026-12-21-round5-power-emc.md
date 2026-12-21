# Round 5 power and EMC delta review (TA6586 and DRV8874)

21 December 2026. Independent read-only review by the Power Electronics role at git HEAD `329ea02`. No board, schematic or project file was edited. Scratch work, refilled copies, scripts and solver output are in `PCB/.work/r5pe/` (git-ignored). Round 4 baseline: boards at `4319d63`.

Read first: `2026-12-21-power-emc.md` (previous review), `2026-12-21-round5-rework.md`, `2026-12-21-owner-remarks-opus-review.md`, both board files.

Labels: **[M]** measured in the .kicad_pcb with KiCad 10.0.9 `pcbnew` on scratch copies; **[C]** calculated by hand from the numbers shown; **[S]** solved with `pcb-current-check` (DC, 2 copper layers, 1 oz, 0.1 mm grid); **[D]** datasheet in `docs/datasheets/`; **[U]** unverified or unknown.

Tool note. `pcb-current-check` ran with KiCad's Flatpak Python plus PyMuPDF installed into the scratch folder (`.work/r5pe/pylib`, nothing installed system-wide). It models F.Cu and B.Cu only, so In1/In2 and the BAT_SYS pour are hand-checked. A fresh DRC of the HEAD boards (scratch copies, `--refill-zones --schematic-parity --all-track-errors`): 0 errors, 0 unconnected, 0 parity issues on both [M]. The only warnings are footprint-library ones, which differ from the round 5 count because the copies had no library table context.

## Verdict

Round 5 does what it set out to do for current capacity: the DRV8874 OUT2 neck, the weakest copper of the last review, is fixed, and every motor path now has margin of at least 1.7x. The bulk caps, the Kelvin taps and the buck loop are not worse. Two things got worse and one is a process gate:

1. **TA6586: SDA, SCL and LINE_R now run 0.25 mm from motor-output copper for tens of millimetres, and LINE_L detours 117 mm past the M1 wire pads.** The motor zones flood around existing signal tracks. This is a crosstalk regression created by round 5 (R-A below).
2. **TA6586 stall ripple per cap rises to about 1.9x the Panasonic FK rating** with C14 DNP (R-B). Accepted by the owner decision, but the effect is large and the fitted can is not the FK part.
3. **Gate (process): the saved DRV8874 board has no stored fill on any outer zone** (G1). The Gerbers are right only if the export refills zones.

No electrical finding blocks the order if G1 is satisfied. R-A is the one to fix if another layout round is open.

## Assumptions (not datasheet values)

| ID | Assumption |
| --- | --- |
| A1 | DRV8874: 1.5 A per motor, current-limit upper tolerance 1.65 A used for copper (as in the earlier review). Ripple on the supply 0.5 x motor current per channel, both channels in phase. |
| A2 | TA6586: 3.15 A per motor at stall (6 V motor, 4 ohm, full 3S), no current limit. Not a datasheet value. |
| A3 | 5 V load 0.93 A worst case, AP63205 limit 2 A. |
| A4 | 1 oz outer, 0.5 oz inner (not stored in the board files). |
| A5 | Plated barrel 25 um; prepreg 0.10 to 0.19 mm (0.15 mm used); core In1 to In2 about 1.1 mm; er 4.4. All fab typical, stackup not stored in the board files. |
| A6 | Harness inductance 0.3 to 3 uH (1 uH nominal) and total loop resistance 0.037 to 0.05 ohm (cap ESR from the FK datasheet plus 10 mohm wiring). No battery impedance is known. |
| A7 | Edge-coupling between two 0.2 mm tracks 0.25 mm from a 12 V copper edge: 0.1 to 0.2 pF/cm. Typical for coupled microstrip on thin prepreg, not measured here. |
| A8 | I2C bus capacitance about 50 pF (previous review), pull-up 4.7 kohm. |

## What changed, in numbers [M]

| Item | TA6586 round 4 | TA6586 HEAD | DRV8874 round 4 | DRV8874 HEAD |
| --- | --- | --- | --- | --- |
| Bulk caps fitted | C11, C13, C14 (1410 uF) | C11, C13 on top (940 uF), C14 DNP | C11, C13, C14 (1410 uF) | C11, C13 on top (940 uF), C14 DNP |
| C11/C13 pad vias (BAT_SYS / GND) | 4 / 2 and 4 / 4 | 4 / 2 and 4 / 2 | 4 / 2 and 4 / 4 | 4 / 2 and 5 / 3 |
| Nearest driver VM pin from C11 / C13 | 12.3 / 12.1 mm | 14.7 / 14.4 mm | 15.6 / 15.4 mm (C14 7.8) | 9.3 / 9.8 mm |
| Motor-node copper, tracks only | about 197 mm2 | tracks plus zones: up to about 620 mm2 | about 90 mm2 | tracks plus zones: up to about 450 mm2 |
| In2 BAT_SYS pour area | 943 mm2 | 920 mm2 | 1016 + 61 mm2 | 979 + 61 mm2 |
| Motor connector | JST XH | 2 wire pads 1.3/2.4 mm, 5 mm pitch | JST XH | same |
| Outer GND pour | F and B | F and B, motor GND spokes 0.8 mm | none | F.Cu pour 1171 mm2 |

Track and via diff against round 4 [M]: `INA_INP`, `INA_INN`, `BAT_IN`, `SW_BUCK`, `BST_BUCK`, `+5V` are identical on both boards (same segments, same vias), and the footprints R4, R5, R6, C15, C32 to C36, L1, U18, U19, U13, C37 did not move.

## Findings

### Gate before ordering (process)

**G1. The saved DRV8874 board has no stored fill on its outer zones. [M]**
In `MiniSumo_DRV8874.kicad_pcb` the F.Cu GND pour, all 12 motor zones and all 167 teardrops have filled area 0. On the TA6586 board only the 156 teardrops are unfilled. Solving the DRV8874 motor nets on the stored file gave "terminal U6.10 not connected to M2.2" for `M_L_2`; after a refill it solves. `scripts/export_fab.sh` uses `--check-zones`, which refills when needed, and DRC uses `--refill-zones`, so the next export should be right. Action: after the export, open the F.Cu Gerber of the DRV8874 board and confirm the pour, the motor zones and the teardrops are present (or refill and save the board before export). Note: `scripts/export_fab.sh` shows as modified in the working tree; it was not touched by this review.

### Recommended (ranked)

**R-A. TA6586: motor-output copper now sits 0.25 mm from I2C and line-sensor tracks. [M] [C]**
Length of each victim track within a given edge gap of the motor nets (tracks plus filled zones), round 4 against HEAD:

| Net | Layer | within 0.5 mm, r4 to r5 | within 1 mm, r4 to r5 | closest gap, r5 |
| --- | --- | --- | --- | --- |
| SCL | F.Cu | 2.5 to 27.5 mm | 4.0 to 38.2 mm | 0.25 mm |
| SDA | F.Cu | 0 to 7.8 mm | 0 to 15.0 mm | 0.25 mm |
| SDA | B.Cu | 6.0 to 19.0 mm | 10.8 to 22.2 mm | 0.25 mm |
| LINE_R | F.Cu | 0.5 to 5.2 mm | 2.5 to 6.5 mm | 0.25 mm |
| LINE_L | B.Cu | 0 to 0 mm | 0 to 13.5 mm | 0.75 mm |

The 0.25 mm is the zone clearance. The zones are filled around existing signal tracks, so the signal runs sit in the gaps of the motor copper. SCL near x 142 to 171, y 101 to 119 (the whole driver and wire-pad band); LINE_L on B.Cu at x 158 to 170, y 115 to 118, which passes about 0.75 mm from the M1 wire pads.

Effect estimate. With A7 (0.1 to 0.2 pF/cm) 27 mm of SCL couples about 3 to 5 pF to a motor node that swings up to the pack voltage. Against A8 (50 pF, 4.7 kohm) the charge divider gives about 12.6 V x 4 / 54 = 0.9 V of glitch for an edge faster than the 250 ns RC. A 0.9 V upward glitch on a low line is near the 0.3 x 3.3 V = 1.0 V input-low threshold; a downward one on a high line leaves 2.4 V against the 2.31 V (0.7 x 3.3 V) input-high threshold. That is little margin, and both numbers rest on A7 and on the TA6586 edge rate, which its datasheet does not give [U]. For comparison the DRV8874 has 150 ns 10 to 90 % output edges at 24 V [D], about 128 V/us [C]. A 12.6 V pack at that slew would give a comparable glitch. This is exactly the exposure the earlier R6 warned about, now larger.

The DRV8874 board is not affected: closest signal to motor copper is 4.4 mm (SCL B.Cu) and 6.6 mm on F.Cu, nothing within 4 mm [M].

LINE_L on TA6586 is now 117 mm (F 35 mm, B 81 mm), 24 % of the B.Cu part over the `BAT_SYS` pour (motor rail) instead of GND, 13.5 mm within 1 mm of motor copper and 29.8 mm within 2 mm [M]. It reaches the RP2040 ADC pin straight from the sensor header with no filter on the board (net list: header pin 6 to U15 pin 19) [M]. Source impedance of the sensor module is [U]. A spike of the size above on a 117 mm track (about 175 pF by A8 scaling) would be around 0.1 V for a microsecond or two [C, A7], which can land in an ADC sample.

Fix, cheapest first:
1. Give the motor zones a larger clearance to every non-motor net: custom rule or per-zone clearance 0.6 to 1.0 mm. DRC will then flag the few signal tracks that sit between motor pads and trunks; those need a local reroute. Costs a few mm2 of motor copper that carries 3.15 A at 3 A/mm peak anyway.
2. Re-route LINE_L along GND-referenced F.Cu, away from the M1 pads (the round 5 report says the best of 12 grid-router orders was used; hand route the last 40 mm).
3. If no routing round: 100 pF to 1 nF to GND at the RP2040 side of LINE_L, SDA and SCL is not recommended for I2C (400 kHz rise-time budget is 300 ns). Instead confirm at bring-up with a scope on SDA and SCL with both motors chopping, and oversample LINE_L in firmware.

**R-B. TA6586 bulk ripple with C14 DNP. [C] [D with a caveat]**
Total BAT_SYS bulk is 940 uF on both boards. The part is KNSCHA C3445246 (`docs/` has no datasheet for it [U]); the figures below use the Panasonic EEEFK1E471P because it is the only 470 uF 25 V datasheet in the repo: 850 mA rms at 100 kHz and 105 C, ESR 0.08 ohm at 100 kHz and 20 C [D].

| Case | caps | rms per cap | against 850 mA | dissipation per cap | rated dissipation |
| --- | --- | --- | --- | --- | --- |
| DRV8874, 1.5 A total (A1) | 3 (r4) | 0.50 A | 0.59 x | 20 mW | 58 mW |
| DRV8874 | 2 (HEAD) | 0.75 A | 0.88 x | 45 mW | 58 mW |
| TA6586 stall, 3.15 A total (A2) | 3 (r4) | 1.05 A | 1.24 x | 88 mW | 58 mW |
| TA6586 stall | 2 (HEAD) | 1.57 A | 1.85 x | 198 mW | 58 mW |

DRV8874: still inside the rating, ambient 105 C basis, so acceptable. TA6586: stall is not continuous and the 105 C rating basis is conservative at 25 to 40 C ambient, but 3.4x the rated heating at stall will shorten life if pushing matches last tens of seconds. The earlier review already flagged 1.24x; the owner decision to DNP C14 raises it to 1.85x. Options: accept with a record (the 2S-only TA6586 is the legacy board), or fit a 330 to 470 uF can elsewhere (round 5 found no top slot), or cap the TA6586 duty in firmware. The KNSCHA rating is [U]; getting its datasheet is cheaper than any of these.

**R-C. TA6586 to DRV8874 I2C pull-ups are DNP on both boards (R9, R10). [M]**
`R9` and `R10` (4.7 kohm) are marked DNP at HEAD and were at round 4. The previous review, and this one, analyse the buses as if they were fitted (A8). The interface report notes "no board bus pull-ups" and says to check the OLED module's own pull-ups. If the module has none, SDA and SCL float. Confirm the intent (module pull-ups, value [U]). A weaker pull-up (10 kohm) slows the glitch recovery in R-A but does not change its amplitude.

**R-D. Pad 17 and the DRV8874 pour: thermal gain is modest, not quantified. [M] [C]**
- Pad 17 of U6 and U7 is solidly tied to the new F.Cu GND pour (pad zone connection FULL) with 8 vias each [M]. The pour reaches the pad only through its top and bottom ends; the pins on the long sides keep it back by 0.3 to 1 mm [M].
- Hand estimate of that top path: two 3.4 mm wide necks of about 1 mm (about 11 K/W) plus spreading into 1 oz copper from a 2.3 mm equivalent radius to 10 mm (about 17 K/W), so roughly 25 to 30 K/W in parallel with the via path [C, A4]. It helps a little; it is not the main path.
- The inner planes are 0.5 oz (A4), so the 8 vias still carry most of the heat. Board RthJA is not known [U], and the earlier 24 K estimate at 1.5 A rests on the TI RthJA of 36 K/W [D] which is a JEDEC figure. Check case temperature at 1.5 A stall at bring-up (a 30 s stall with a thermocouple is enough).
- B2 (via-in-pad) is unchanged and open; see closure table.

**R-E. Wire-pad motor outputs: mechanical and assembly notes, electrically fine. [M] [C]**
- Current. 1.3 mm hole with 2.4 mm pad: annular ring 0.55 mm [M]. Plated barrel about 0.10 mm2 (A5), 0.26 mohm over 1.6 mm, 3 mW at 3.15 A [C]. The solder joint around a 0.5 mm2 wire carries 3.15 A over a 4 mm hole perimeter: 0.8 A/mm [C]. The wire is the limit: 0.5 mm2 at 3.15 A is 6.3 A/mm2 over a short run, about 0.34 W/m [C]. No datasheet for a wire or the BT2.0/XT30 contact was used [U].
- Edge. Pad copper is 3.68 mm from the board edge, pad to pad 2.6 mm [M]. Both fine.
- Heat sink while soldering. The motor zones connect to the pads solidly (zone connection FULL) with 120 to 190 mm2 of 1 oz copper per net across both layers [M]. Hand soldering 0.5 mm2 wire into that needs a hot, clean iron. The same applies to the TA6586 DIP pins 5 to 8, which also sit in solid zones. Thermal spokes of about 0.8 mm would keep 3.15 A flowing and make the joint easier; this is optional.
- Strain. There is nothing holding the wire except solder. Add a cable tie point or adhesive on the chassis side; a pulled wire tears the pad off. Not an electrical item.

### Accepted (no action)

**AC-1. Hot-plug overshoot with 940 uF. [C, A6]** Series RLC step response with the full 13.05 V and a nominal 1 uH harness: 3 caps (R about 37 mohm) gives zeta 0.69 and 4.8 % overshoot; 2 caps with the same total R gives 11 %, with R rising to 50 mohm from the ESR of two caps gives 2.4 %. At 3 uH, 21 % to 34 % (peak 15.8 to 17.5 V). So the reading depends on loop R and L, which are unknown [U]; the cap count change does not move it out of the range of the earlier estimate. DRV8874 side: VM absolute maximum 40 V [D], caps 25 V, D1/D101 SMBJ15A populated [M], so accepted. TA6586 side: absolute maximum 15 V [D]; at 2S (8.4 V) the worst case is about 11.3 V, acceptable. A 3S pack with a long harness could pass 15 V: the owner's "2S ONLY" silkscreen is present twice in the board file [M] and is the only protection.

**AC-2. Stall sag and inrush. [C]** Energy buffered by 940 uF: 0.67 V drop per 100 us of an unsupplied 6.3 A (TA6586 stall, A2), 6.7 V per ms. The pack and harness impedance set the real sag and are unknown [U]. Compared with 1410 uF the drop is 1.5 times larger for the same interval. The first-order result is that the driver sees the pack, not the caps, after about 100 us. No action; measure at bring-up with a scope on BAT_SYS during a stall start.

**AC-3. Bulk caps to the drivers. [M] [C]** TA6586 distance rises by 2.4 mm (12.3 to 14.7 mm), DRV8874 falls from 15.6 to 9.3 mm. Both are on the same pour with 4 to 5 BAT_SYS and 2 to 3 GND vias per pad, each 0.8/0.4 via about 2.3 A at 10 K [C]. Plane loop over 15 mm between In2 and In1 at 1.1 to 1.3 mm spacing is about 1 to 2 nH, and the vias add about 0.5 nH [C, A5]. The can's own ESL is not in the repo [U] and dominates; the 100 nF per driver (`C9`, `C10`) does the fast job, as before. Round 5 changed the cap side from B.Cu to F.Cu, so BAT_SYS reaches In2 through In1: no worse than before [C].

**AC-4. 5 V rail ripple. [C] [D]** Unchanged: 2 x 22 uF (`C35`, `C36`) and 100 nF per the AP63205 table, 1.1 MHz switching [D], 0.73 A peak-to-peak inductor ripple (previous review). Capacitor-only ripple 3.8 mV peak-to-peak for one 22 uF, 1.9 mV for two, with no DC-bias derating (derating not known [U]). The 5 V net has no new copper.

**AC-5. Capacitive coupling of the larger motor nodes. [C, A5, A7]** Using 26 pF/cm2 (0.15 mm prepreg, 20 to 39 pF/cm2 for 0.19 to 0.10 mm) over In1 on F.Cu and over In2 on B.Cu: TA6586 adds up to about 110 pF across four nodes (about 28 pF per node); DRV8874 adds up to about 100 pF (about 25 pF). Part of the zone area has no reference plane under it (antipads at the via arrays), so these are upper bounds. Displacement current per node is C x dV/dt: DRV8874 3 to 3.5 mA at 128 V/us [D, C]; TA6586 [U], at an assumed 100 V/us 2.8 mA. Against 1.5 to 3.15 A of motor current this is about 0.1 to 0.2 %, and the switching loss C x V2 x f is below 0.1 mW at an assumed 20 kHz. Return current goes to In1 GND under F.Cu (tight loop) and to In2 under B.Cu (BAT_SYS bypassed by the bulk caps and the 100 nF per driver, or GND). The area increase does not change the EMC picture by itself. What does is the coupling into neighbouring signals (R-A). The motor leads are unfiltered, as with the JST connector.

**AC-6. 0.45 mm OUT2 necks with 2 vias. [S] [C]** See the closure table.

## Copper against current [S]

Solver run per motor net at the assumed currents, 1 oz, driver pin or pins to the wire pad. Round 4 figures on the same cases for comparison (the connector position differs, so the drop is not like for like).

| Net | Current | Drop r4 to r5 | Peak A/mm r4 to r5 | Area above 3.7 A/mm | Worst spot r5 |
| --- | --- | --- | --- | --- | --- |
| TA6586 `U6_5` | 3.15 A (A2) | 8.9 to 6.0 mV | 3.9 to 2.6 | 0 | F.Cu (153.5, 107.5) |
| TA6586 `U6_7` | 3.15 A | n/a to 6.7 mV | n/a to 3.0 | 0 | B.Cu (145.1, 112.0) |
| TA6586 `U7_5` | 3.15 A | n/a to 6.0 mV | n/a to 2.6 | 0 | F.Cu (167.6, 111.6) |
| TA6586 `U7_7` | 3.15 A | 8.6 to 6.5 mV | 4.0 to 2.7 | 0 | B.Cu (157.9, 111.9) |
| DRV8874 `M_L_1` | 1.65 A (A1) | 4.6 to 1.7 mV | 4.5 to 2.0 | 0 | F.Cu (145.9, 108.3) |
| DRV8874 `M_L_2` | 1.65 A | 10.3 to 2.9 mV | 6.0 to 4.7 | 0.3 mm2 to 0 | F.Cu (153.1, 107.3) |
| DRV8874 `M_R_1` | 1.65 A | n/a to 1.9 mV | n/a to 2.2 | 0 | F.Cu (159.2, 108.2) |
| DRV8874 `M_R_2` | 1.65 A | n/a to 3.0 mV | n/a to 4.7 | 0 | F.Cu (166.4, 107.3) |

Loss in each net is 0.02 W or less [S]. The 4.7 A/mm peaks sit at the corner where the 0.45 mm OUT2 neck meets the pad; the neck itself carries 1.65 / 0.45 = 3.7 A/mm [C]. IPC-2221 external for an infinite 0.45 mm x 35 um trace: 16 K at 1.65 A, 13 K at 1.5 A [C]; the real neck is about 1 mm long and ties into a flare zone, so the true rise is lower. Via arrays carry the layer change: DRV8874 OUT2 has 2 vias at the neck plus 6 more in the zones; TA6586 U7_7 has the fewest vias (4), 0.8 A per via at 3.15 A [C], against 2.3 A per via at 10 K.

The solver does not model In1, In2, or the DIP pin resistance; the TA6586 GND return through U6.3 and U7.3 (0.8 mm spokes, F and B pours plus inner planes) was not extracted and stays [U], but the spoke width doubled, so the earlier estimate of 0.44 A per inner spoke only improved.

BAT_SYS In2 pour: the width between R4 (x 179.5) and the driver pins (x 150 to 166) is 21 to 25 mm on both boards at HEAD; the 1.0 mm minimum reported at x 147 is a dead-end tail west of the drivers, not in the current path [M]. The earlier 25 to 50 mV hand estimate at 6.3 A is not re-derived [U].

## Unchanged items, checked [M]

- **INA237 Kelvin taps.** `INA_INP` and `INA_INN` on both boards: same segments and vias as round 4; R4, R5, R6 and C15 did not move. B1 stays closed. The new DRV8874 F.Cu GND pour is GND, so it cannot short the taps back to load copper; the rule area over the INA237 and R4 block exists in the file. The F.Cu pour near the INA pair is GND, which is a good neighbour.
- **AP63205 loop.** `SW_BUCK` and `BST_BUCK` identical; `C32` to `C36`, `L1`, `U18` unmoved. `C33.1` still reaches `U18.3` by F.Cu tracks on both boards, closing the earlier R4. GND vias within 3 mm of the pads: DRV8874 C32.2 5, C33.2 2, C35.2 2, C36.2 3, U18.4 2; TA6586 3 to 4 each [M]. DRV8874 gained one via each at C36.2 and C32.2 and the top pour joins their GND pads.
- **VM pins.** U6.11 and U7.11 each have 2 BAT_SYS vias within 3 mm (R2 stays closed).

## Closure of the earlier review

| Earlier item | Status at HEAD | Basis |
| --- | --- | --- |
| B1 INA237 Kelvin taps on DRV8874 | **Closed** (round 4, unchanged in round 5) | [M] diff identical |
| B2 via-in-pad under U6/U7 pad 17 | **Open, accepted risk.** 16 vias unchanged. Drivers are now hand-soldered later, so the wicking concern moves from fab reflow to hot-air or paste work on the EP. | [M] |
| B3 TA6586 without clamp (15 V) | **Closed by owner decision**: "2S ONLY" silk present twice; no clamp on the board. Residual risk: wrong pack or long harness. | [M] |
| R1 DRV8874 OUT2 neck | **Closed**: 0.45 mm, 2 vias, solver drop 10.3 to 2.9 mV, no region above 3.7 A/mm | [S] [M] |
| R2 U6.11 one via | **Closed** (2 vias, unchanged) | [M] |
| R3 DRV8874 bulk GND vias | **Closed**: C11 2, C13 3; C14 DNP | [M] |
| R3 TA6586 stall ripple | **Open, worse**: 1.85x rating with C14 DNP (R-B). C13 GND vias fell from 4 to 2. | [C] |
| R4 C33 link | **Closed** (F.Cu tracks on both boards, unchanged in round 5) | [M] |
| R5 DRV8874 buck GND vias | **Closed**: C35.2 2, C36.2 3, C32.2 5 within 3 mm | [M] |
| R6 TA6586 I2C beside motor outputs | **Open, worse** (R-A) | [M] |
| R7 I2C on B.Cu over BAT_SYS | **Open, slightly worse**: TA6586 SDA B.Cu 62 mm, 81 % over BAT_SYS (was 54 mm, 69 %); DRV8874 SCL B.Cu 54 mm, 60 % (was 41 mm, 51 %) and SCL F.Cu has 16 % void under it | [M] |
| R8 buck thermal at 2 A | **Open** (unchanged, bench) | |
| R9 minor items | Unchanged | |

## Not verified

Bench behaviour of any item; real stackup and prepreg thickness; fab via plating; KNSCHA C3445246 ripple and ESR; TA6586 output edge rate; battery and harness impedance; motor stall current; In1 and In2 current and thermal behaviour; DRV8874 board thermal resistance; the SMBJ15A datasheet; the OLED module's pull-ups; EMC emissions (no pre-compliance run); BT2.0 and XT30 contact ratings. A clean DRC does not prove the boards work.

## Files

- Report: `/media/user/D/Robots/joltik-v2-mini-sumo/PCB/reports/review/2026-12-21-round5-power-emc.md`
- Scratch (git-ignored): `/media/user/D/Robots/joltik-v2-mini-sumo/PCB/.work/r5pe/` (refilled board copies, scripts `a.py`, `cap.py`, `cap2.py`, `cop.py`, `diff.py`, `ep.py`, `buck.py`, solver cases `ta_cases.json`, `drv_cases.json`, outputs `ta_cc.txt`, `drv_cc2.txt`, `drc/`).
