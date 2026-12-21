# Owner remarks on Rev 2.1 layout: feasibility review

21 December 2026. Read-only review by the PCB Layout role. No board, schematic, panel, project or fab file was edited. Board copies, scripts and outputs are in `PCB/.work/owner-review/` (git-ignored): `inv.py` (inventory and track widths), `area.py`, `ttop.py`, `free.py` (free top-side area), `padhit.py` (copper under candidate pads), `neck.py`, `zl.py` (zones), `silkarea.py`. Read first: `AGENTS.md`, `docs/fabrication-rules.md`, both `2026-12-20-rev21-*-routing.md`, `2026-12-21-power-emc.md`, `2026-12-21-final-verification.md`, `journal/decisions/2026-12-20-rev21-oled-placement-i2c.md`, `fab/MORNING_CHECKLIST.md`.

Labels: **[M]** measured in the board files (KiCad 10 pcbnew on copies), **[C]** calculated from the numbers shown, **[D]** datasheet in the repo or cited URL, **[U]** unverified.

## Summary

| # | Remark | Verdict | Effort (routing rounds) |
| --- | --- | --- | --- |
| 3 | Silk cleanup and TSOP pin labels | **Do** | 0.5 per board |
| 4 | Electrolytics off the bottom, under the OLED | **Do partially**: C11/C13 to the top under the OLED on both boards, only after the owner measures the real standoff; C14 needs a separate decision | 1.5 to 2 per board, plus a schematic/BOM change for C14 |
| 1 | Power and motor copper as pours | **Do partially**: DRV8874 OUT2 neck and via, an F.Cu GND pour on DRV8874, wider GND spokes on TA6586 U6.3/U7.3. No wholesale motor-net or BAT pours | 1 (DRV8874), 0.5 (TA6586) |
| 2 | Widen signal tracks | **Do not** globally. Use teardrops on vias and THT pads; optionally widen `3.3V` where free | 0.5 per board |

The premise of remark 4 is partly wrong: **all three cans (C11, C13 and C14) are on the bottom on both boards** [M]. None is on the top today.

## Remark 4: electrolytic capacitors off the bottom side

### Where they are now [M]

| Board | C11 | C13 | C14 |
| --- | --- | --- | --- |
| DRV8874 | B, (150.7, 91.9), rot 0 | B, (164.6, 91.9), rot 0 | B, (165.25, 112.85), rot 0 |
| TA6586 | B, (156.2, 94.9), rot 90 | B, (167.9, 94.9), rot 90 | B, (179.6, 94.9), rot 90 (under the buck: U18/L1/C35/C36 are on top there) |

Footprint `CP_Elec_10x10.5`, pads 4.4 x 2.5 mm, courtyard 13.4 x 11 mm. Part C3445246 (KNSCHA 470 uF 25 V, D10 x L10.5 from the LCSC listing). That datasheet is not in the repo, so its height tolerance is [U].

### OLED shadow and free top area

- DP0 footprint: four THT pins at x 140.74, y 90.60 to 98.22 [M]. Its module silk outline (partly deleted earlier) spans x about 139.1 to 174.4 and y 88.8 to 100.5 [M]. The decision note says the module covers U18, U19, C35 and C37, so the real module reaches x of about 177 [M from the note; module size U].
- Top-side parts inside the shadow on both boards: only C32 (x 168.2 to 172.8), U18 and U19 [M]. **x 142.1 to about 167.9 and y 86.4 to 101 have no top footprints on either board** [M, `free.py`].
- Two 10 mm cans fit there, rotated 90 deg (pads along y): courtyard slots x 142.1 to 153.1 and 156.1 to 167.1, y 86.4 to 99.8 [M]. **A third 10 mm can does not fit** (3 x 11 = 33 mm, only 25.8 mm are free before the C32 courtyard) [C]. Three 8 mm cans (8.6 mm courtyard) would touch courtyards (25.8 mm needed) [C]. That is legal but tight and breaks the 0.5 mm body spacing used in placement.
- **No free 10 mm slot exists anywhere else on the top** of either board [M, grid scan at 0.5 mm steps, 0.7 mm edge margin, THT pads plus 0.3 mm]. The only other free 8 mm slot is x 130.6 to 139.2, y 86.4 to 97.4, between U15 and DP0, outside the shadow. It is 0.5 mm from the `5V_SEN` socket, so a can there could block cable plugging [U].

### Display standoff against the can height

Owner's stack: board socket "PBS 1x04 / KLS1-208-1-04-S" and display pins "KLS1-207-1-04-S / PLS-4".

| Part | Value | Source |
| --- | --- | --- |
| KLS1-208-1-XX-S female header body height | **8.4 mm** ("High 8.4mm"), tail 3.2 mm | [D] KLS drawing, https://static.chipdip.ru/lib/603/DOC047603937.pdf |
| KLS1-207-1-XX-S male header insulator height | **2.54 mm**; mating pin L2 6.0 mm, tail L1 3.0 mm | [D] KLS drawing, https://static.chipdip.ru/lib/164/DOC045164137.pdf |
| Height tolerances of both | not given (only pitch tolerances ±0.20 and ±0.15) | [U]; I assume ±0.2 mm below |
| Can height | C3445246: 10.5 mm nominal [L], tolerance [U]. Panasonic EEE-FK1E471P (G case): 10.2 ±0.3 mm, so 10.5 max | [D] `docs/datasheets/Panasonic-FK-SMD-datasheet.pdf` |

The figures are the generic KLS series drawings. That the owner's parts are genuine KLS is [U].

- **Configuration A, normal:** the male insulator sits under the display and the 6.0 mm pins go into the socket. The insulator rests on the socket top (6.0 mm pin < 8.4 mm body). Module underside = 8.4 + 2.54 = **10.94 mm** above the board [C].
  - Gap to a 10.5 mm can: **+0.44 mm nominal** [C].
  - Worst case with the assumed ±0.2 header tolerances, and the can at up to 10.8 mm if its tolerance is like the FK ±0.3: 10.54 - 10.8 = **-0.26 mm, interference possible** [C, U tolerances].
  - With the FK part (10.5 max): gap 0.04 to 0.84 mm [C].
- **Configuration B:** the insulator is on top of the display, or the display is pressed down to the socket. Module underside at about 8.4 mm: **cans do not fit** [C].
- The underside of the 0.91" module (FPC fold, passives, solder joints) is not in the repo [U]. Any part there eats the 0.44 mm.

**Conclusion: the stack gives zero to half a millimetre of clearance, not a real margin.** The earlier owner check ("height has margin") was about U18 and L1, which are 2 to 3 mm parts, not 10.5 mm cans. Before moving anything, the owner should measure on a real assembly the distance from the board top to the lowest point of the module underside. The target is at least 11.3 mm for a 10.5 mm can with 0.5 mm air. If the margin is short, these fixes are cheap and need no layout change: an extra 2.54 mm spacer or a longer-insulator male header (about 13.5 mm), or the FK 10x10.2 part.

### What to change (if the measurement passes)

**Both boards, C11 and C13:** move to F.Cu inside the shadow, rotated 90 deg, centres at about (147.6, 93.1) and (161.6, 93.1). BAT_SYS (+) pad toward the In2 pour vias. The BAT_SYS and GND vias of the old pads are nearby and reach F.Cu, so the via strategy stays: through In2 BAT_SYS and In1 GND. Copper now under the new pad rectangles (0.2 mm clearance) [M]:
- DRV8874: about 12 signal tracks (`LINE_L`, `LINE_R` x8, `+5V` x2, `3.3V` x4, `START`, `SEN_FR`, `MOTOR_EN`) and 6 vias.
- TA6586: about 20 track pieces (`AIN_L_5V` x4, `BIN_R_5V` x3, `LINE_L` x3, `SDA`, `+5V`, `3.3V`, `LINE_R`) and 6 vias, plus the F.Cu GND pour (it refills).

Tracks may pass under the can body between the pads; vias under the body must be tented [U, fab tenting setting not checked]. The freed bottom area takes the rerouted tracks. Distances to the drivers stay about the same (11 to 16 mm), so the power review's bulk-cap verdict holds [C].

**C14 has no slot under the OLED. Options, ranked:**
1. **DRV8874: make C14 DNP or remove it** and keep 2 x 470 uF = 940 uF. The DRV8874 limits current at about 1.5 A per channel (A1 of the power review). Ripple about 1.5 A rms worst case against 2 x 0.85 A rated [C, D]: same per-cap stress as now with two caps sharing instead of three. It is a netlist/BOM change: it needs a recorded decision and the Circuit Design role.
2. **TA6586: keep three caps.** It has no current limit, and the power review already finds the stall ripple (3.2 A rms) above three caps' rating (2.55 A) [C]. Put C14 as an 8 mm can on top at x 130.6 to 139.2, y 86.4 to 97.4 (outside the shadow, visible, 10.5 mm tall). Candidate value: 330 uF 25 V in 8 x 10.2 (EEEFK1E331P, 600 mA) [D]. Total 1270 uF. Rerouting: about 9 track pieces and 2 vias under the pads [M]. Check cable access to `5V_SEN` [U].
3. A flat bottom alternative (MLCC or polymer bank) does not reach equal capacitance: 22 uF/25 V 1206 X5R keeps only about 8 to 10 uF at 12 V [U, DC-bias not from a datasheet in the repo]. Not recommended as a 470 uF replacement.
4. A lower 470 uF/25 V can of equal capacitance: none in the FK datasheet (25 V at 220 uF or more is 10.2 mm tall in every size) [D]. Other series were not searched [U].

**What stays on the bottom after the move [M]:** SMD parts at 1.2 mm or less, plus D1 SMBJ15A (SMB, about 2.3 mm [U]) and test pads on DRV8874. THT tails then set the floor: socket tails 3.2 mm from the body (about 1.6 mm below the board) [D], JST XH, DIP-8 (TA6586), XT30U and header tails. These are trimmable. Removing the cans buys about 9 mm of clearance under the OLED zone [C].

**Risks:** reflow of the cans moves from the bottom to the top. Both sides are already assembled (49 top parts), so there is no extra assembly side [M]. The CPL side and rotation of C11/C13 change. CP_Elec uses the +180 rule and a top/bottom formula, so the rotation audit and the polarity check in the fab preview (F3) must be redone. Silk polarity marks will be hidden under the module (acceptable, but print "+" outside the pads where possible). Hand access to DP0 pins stays as it is.

**Invalidates:** both routing reports (placement and F.Cu routing), `2026-12-21-power-emc.md` bulk-cap section (re-check only), `2026-12-21-final-verification.md` (DRC, BOM/CPL, hashes), `assembly/CPL_rotation_audit.md`, panel and Gerbers. C14 changes need a schematic edit and a `journal/decisions/` entry.

## Remark 1: pours for motor and power copper

### What exists [M]

- DRV8874: no outer-layer pours at all. In1 GND, In2 GND plus the BAT_SYS pour (full connection).
  - Motor trunks 2.0 mm (6 to 13 mm long).
  - OUT1 necks 0.45 mm x 2.1 to 2.6 mm; OUT2 necks **0.3 mm x 1.7 mm**, each crossing one 0.8/0.4 via.
  - BAT_IN: 2.6 mm F + 1.8 mm B in parallel.
- TA6586: F and B GND pours (spokes 0.4/0.3), motor trunks 2.6 mm, 1.4 mm bridges.

### What it would buy (numbers)

1 oz copper is 0.49 mOhm per square [C].

- DRV8874 M_L_2 path: about 6 to 8 mOhm (layout solver 9.1 mV at 1.5 A; hand sum 2.8 neck + 1.3 + 0.9 via + 3.3 trunk) [C].
  - Halving it with pours saves about 4 mOhm, which is **9 mW per channel at 1.5 A** [C].
  - The loop it sits in is DRV8874 RDS(on) about 200 mOhm (HS + LS typical [D]) plus the motor winding (about 4 ohm, assumption A2). The copper change is **about 0.1 % of the loop**: no measurable torque or current gain [C].
- TA6586 trunks: about 3 mOhm each, 30 mW at the 3.15 A stall assumption. A pour could save about 15 mW [C]. The TA6586 output drop is 0.42 V at 3 A [D], about 140 mOhm effective.
- The weakest current element is **not copper but the motor connector**. JST XH is usually rated 3 A per contact [U, no XH datasheet in the repo]. The TA6586 stall assumption is 3.15 A. Worth checking before spending effort on copper.

The one real copper weak point is the **DRV8874 OUT2 neck** (power review R1: 25 to 32 K IPC rise, the only element below 2x margin) [C].

### Feasibility of the OUT2 neck [M]

`neck.py` on U6:
- Pin 9 (GND) already leaves westward into pad 17. Nothing lies east of pin 9.
- The 0.45 mm attempt failed only because the **diagonal** segment from (152.90, 107.12) to the via (153.80, 107.60) passes the pad 9 corner at 0.145 mm.
- Fix: run the neck straight east at pad width (0.45 mm, inside the y 106.9 to 107.35 pad band) to x of about 153.2, which keeps 0.2 mm to pad 9 at y 107.55. Then flare with a small F.Cu net zone (polygon) southeast to the via. Add a second 0.8/0.4 via. The ceiling is the BAT_SYS 0.4 mm track from (153.55, 106.50) to (155.70, 107.15).
- Mirror the same on U7 (pin 10, M_R_2).
- Expected: neck about 13 K instead of 25 K (same calculation as the power review for OUT1). Via current per via halves [C].

### Recommended scope

**DRV8874:**
1. OUT2 flare and second via on U6 and U7 (above). Optionally the same flare for OUT1 (pin 8, toward pin 7 GND on the west).
2. **An F.Cu GND pour** (and optionally B.Cu), as on TA6586, joined to pad 17 and stitched. It is the useful version of "maximum contact area": TI's thermal guidance wants top copper on the exposed pad [D, DRV8874 datasheet layout section]. Today the EP spreads only through the 8 pad vias into the inner planes.
   - It also joins the buck capacitor GND pads (C32, C35, C36) on top, which helps the AP63205 loop.
   - Keep the pour out of the INA237 Kelvin area around R4 with a rule area, and keep 0.25 mm or more clearance (as on TA6586).
3. Motor trunks: optional zones over the existing 2.0 mm trunks. Benefit below 10 mW [C]. Skip unless they are done anyway.

**TA6586:** wider spokes on the motor GND pins U6.3 and U7.3 (0.8 mm, per-pad override). Today they are 0.4 mm on the outer pours and 0.5 mm inner, about 0.44 A per inner spoke [C, power review]. Keep thermal relief, not solid, because the DIP-8 is hand soldered. No motor-net pours: 2.6 mm already gives 3.9 K at 3.15 A [C].

**Do not** pour `BAT_IN` or `BAT_SYS` on outer layers near R4.
- A same-net pour floods around the Kelvin tap stubs and re-merges the taps with the load copper. That reopens power finding B1, which cost a routing round to close.
- `BAT_SYS` is already an In2 pour. `BAT_IN` is 3.5 mm long at 2.6 + 1.8 mm, with a drop of 1.3 mV at 3 A [layout report].

### Risks

- Outer pours on motor nets enlarge switching-node area. At about 26 pF/cm² to In1 (0.15 mm prepreg, er 4.4 assumed) and 12.6 V per 50 ns edge (assumed), that is about 6.5 mA displacement current per cm² [C]: small, but it goes in the wrong direction.
- Pours near 0.5/0.65 mm pitch pins: keep zone clearance at 0.25 mm. No via-in-pad change (pad 17 vias unchanged, B2 still open).
- `starved_thermal` and island errors need fixing, as on TA6586 (rule areas at THT GND pins).

**Invalidates:** DRV8874 routing report (round 5), power-emc review (delta re-check of R1, R3/R5 GND, Kelvin geometry), final verification DRC/export. TA6586: spoke change only, DRC and export.

## Remark 2: wider signal tracks

### What exists [M]

| | 0.2 mm | 0.15 mm |
| --- | --- | --- |
| DRV8874 | 1716 mm | 1.8 mm (the `U19.8` BAT_IN stub) |
| TA6586 | 1546 mm | none |

The rules are 0.15 minimum and 0.2 default. Pin-escape width is set by pad pitch (0.5 mm on U19, 0.65 mm on U6/U7/U17), not by policy.

### Assessment

- 0.2/0.2 mm is already 33 % above the strictest limit (Elecrow 0.15) [D, `docs/fabrication-rules.md`]. For a small prototype lot the open/short risk at 0.2 mm is not a measurable yield driver [U, no fab yield data].
- Widening to 0.25 mm on Freerouting-packed boards causes clearance errors in the dense areas: U15 to U17, U19, the sensor fan-out. It would need re-routing, which voids every routing review for close to zero benefit.
- The one 0.15 mm stub cannot be widened (pins 7 and 9 sit 0.5 mm apart).
- Mask web is set by pads, not tracks, so it is unaffected either way.

### Better yield measures

1. **Teardrops** (KiCad built-in) on vias and THT pads, and on SMD pads of 0603 and larger. Exclude 0.5 and 0.65 mm pitch ICs. They protect against drill wander and annular-ring breakout. They are generated after routing and checked by DRC. 0.5 round per board.
2. Optionally widen `3.3V`: 0.2 mm, 300 to 330 mm long, about 0.25 ohm per 100 mm [C]. Go to 0.3 or 0.4 mm only where there is free space. Not electrically needed: loads are a few tens of mA, which gives an mV-level drop [C].

**Invalidates:** Gerbers and DRC only, and only if done. No electrical review needed.

## Remark 3: silk cleanup and TSOP labels

### Silk findings

From `raw-2026-12-21-final/drc_panel_strict.json`, panel refs mapped to board refs (DRV8874 = panel ref - 100). Taken before commit d9b3496, which moved "2S ONLY" inside the outline. Re-run after the fix [M].

| Board | Item | Fix |
| --- | --- | --- |
| DRV8874 | L1 ref over C36 pad 1 and over C36 silk | move ref |
| DRV8874 | R5 ref over R5 pad 1 and C35 pad 2, and clipped at the board edge | move or hide ref (as done for R5/R6/C38 on TA6586) |
| DRV8874 | R6 ref over R4 pad 2 | move ref |
| DRV8874 | U24 ref over its own outline; R3 and R10 refs overlapping; TP10 ref over its circle | move refs |
| TA6586 | JP2 ref over its outline; TP10 ref over its circle | move refs |
| both | U15 (RP2040-Zero) outline at the board edge, and pin text "14" over the outline | trim the outline line by 0.2 mm, shift the text |
| DRV8874 top edge (panel y 40.1 to 40.8) | B.Silk header labels `R`, `+5`, `G`, `3V3`, `NC`, `ST` clipped by mouse-bite NPTH holes or at the edge | move the bite tabs in `scripts/panelize.py`, or move the labels 0.5 mm inward |

The board-level DRC does not show these because the board projects allow silk clearance 0. They appear only with the strict panel rules.

### TSOP pinout (verified, not guessed)

| Pad | Net | Function | Position |
| --- | --- | --- | --- |
| 1 | `IR` (to U15 pin 14) | OUT | (118.90, 116.32) |
| 2 | `GND` | GND | (121.43, 116.30) |
| 3 | `TSOP_VS` (R30/C30 filter) | VS | (124.00, 116.28) |

Sources:
- Schematic symbol pins: 1 OUT, 2 GND, 3 VS [M, `MiniSumo_TA6586.kicad_sch`].
- `nets.json` on both boards: as in the table [M].
- Vishay TSOP348xx pinning: "1 = OUT, 2 = GND, 3 = VS" [D, `docs/datasheets/Vishay-TSOP34838-datasheet.pdf`].

The schematic, footprint and datasheet agree. Identical on both boards.

### Room for the labels [M]

- Above the pads there is none: C30 pads end at y 113.83, the TSOP silk box starts at y 114.65.
- Below: the TSOP box bottom line is at y 117.75 to 118.01. The board edge is at y 120.353 (TA6586; the DRV8874 file bbox is 120.48). A footprint dome mark covers x 120.06 to 122.31, y 117.85 to 119.11.
- Labels at the 1.0 mm minimum fit at y 118.2 to 119.2 under pad 1 ("OUT") and pad 3 ("VS").
- "GND" collides with the dome mark. Shorten or remove that mark (cosmetic) and place all three labels at y 118.2 to 119.2.
- The B side is blocked by "JOLTIK HEART" (y 117.5 to 119.2).

### Risk and invalidation

- **Risk:** none electrical. Silk clearance to pads must be 0.15 mm or more, text 1.0 mm or more, stroke 0.15 mm or more.
- **Invalidates:** only the Gerbers, the panel and the fab hashes. Re-run board DRC and strict panel DRC.

## Recommended order

1. **Owner measures the OLED standoff** on the real socket/pin stack. Gate for remark 4. Decide C14: DRV8874 DNP; TA6586 330 uF 8 mm on top, or a taller display spacer. Record it in `journal/decisions/`. The Circuit Design role updates the schematic and BOM.
2. **Remark 4 placement and reroute** on both boards: C11/C13 to the top, C14 per the decision. 1.5 to 2 rounds per board.
3. **Remark 1 partial:**
   - DRV8874: OUT2 flare and second via, then the F.Cu GND pour with the Kelvin and buck rule areas.
   - TA6586: GND spokes on U6.3/U7.3.
   - Done after step 2, because the pour must fill around the final F.Cu.
4. **Remark 2:** teardrops (and optional `3.3V` widening), last copper step.
5. **Remark 3:** silk and TSOP labels last, after all footprint moves. If remark 4 is postponed, do this first: it costs 0.5 round and touches no copper.
6. Then re-run, in order:
   - full DRC with parity on both boards;
   - power/EMC delta review: OUT2 neck, GND pour, Kelvin taps unchanged, bulk-cap distances;
   - independent verification;
   - panel rebuild and strict panel DRC;
   - BOM/CPL regeneration, CPL rotation audit for C11/C13/C14, fab export and hashes.

**Existing reviews made invalid** by steps 2 to 4: both routing reports, `2026-12-21-power-emc.md` (partly), `2026-12-21-final-verification.md`, `assembly/CPL_rotation_audit.md`, `fab/README.md` hashes and the generated fab packages. Step 5 alone invalidates only the fab package and hashes.

## Not verified

- Real OLED standoff and the module underside.
- Height tolerances of the KLS headers and of the KNSCHA can.
- JST XH current rating.
- Chassis envelope on the top side.
- Thermal effect of the DRV8874 F.Cu pour (not simulated).
- Fab via tenting under the cans.
- Alternative low-profile can series (only the FK datasheet in the repo was searched).

No board was changed and no DRC was run on modified copies. All copper and placement proposals still need DRC.
