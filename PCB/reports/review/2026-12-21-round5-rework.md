# Round 5 layout rework (owner remarks A to D), both boards

21 December 2026. PCB Layout role.

Boards edited in place:
- `PCB/boards/TA6586/MiniSumo_TA6586.kicad_pcb`
- `PCB/boards/DRV8874/MiniSumo_DRV8874.kicad_pcb`

Other files changed:
- both `.kicad_sch` (M1/M2 footprint and fields; DRV8874 C14 DNP)
- `PCB/scripts/gen_rev21_schematic.py` (same changes)
- new footprint `PCB/MiniSumo_Motor.pretty/Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm.kicad_mod`

Backups of the HEAD boards, schematics, projects and generator: `PCB/.work/round5/backup/`. Scripts and intermediate boards: `PCB/.work/round5/` (TA6586 in `ta/`, DRV8874 in `drv/`, git-ignored). Nothing committed, nothing ordered.

Labels: **[M]** measured in the board file, **[C]** calculated, **[U]** unverified.

## Result

| Check (KiCad 10, in place, `--severity-all --schematic-parity --all-track-errors --refill-zones`) | TA6586 | DRV8874 |
| --- | ---: | ---: |
| Errors | **0** | **0** |
| Unconnected | **0** | **0** |
| Parity issues | **0** | **0** |
| Warnings | 9 `lib_footprint_mismatch` (same as HEAD) | 9 `lib_footprint_mismatch` (same as HEAD) |
| Strict silk check (silk clearance 0.15 mm, text 1.0/0.15 mm, silk rules as errors) | 0 silk/text findings | 0 silk/text findings |
| `.kicad_pro` diff | none | none |

- DRC reports: [TA6586](../drc/MiniSumo_TA6586_routed.drc.json), [DRV8874](../drc/MiniSumo_DRV8874_routed.drc.json).
- Images, B.Cu mirrored:
  - TA6586: [F.Cu](img/ta6586-round5_F.Cu.png), [In1.Cu](img/ta6586-round5_In1.Cu.png), [In2.Cu](img/ta6586-round5_In2.Cu.png), [B.Cu](img/ta6586-round5_B.Cu.png)
  - DRV8874: [F.Cu](img/drv8874-round5_F.Cu.png), [In1.Cu](img/drv8874-round5_In1.Cu.png), [In2.Cu](img/drv8874-round5_In2.Cu.png), [B.Cu](img/drv8874-round5_B.Cu.png)

A clean DRC does not prove the board works.

Checked unchanged against HEAD by a track/via diff [M]:
- both boards: `BAT_IN`, `INA_INP`, `INA_INN`, `SW_BUCK` and `BST_BUCK`;
- DRV8874: also `BAT_SYS` east of x 168.

So the INA237 Kelvin taps, the INA pair lengths and the AP63205 loop (C32/C33/C35/C36 vias, C33 to U18 link) are as in round 4.

## Before / after [M]

Via counts are vias of the pad's net within 2.2 mm of the pad. "Contact copper" is the union of tracks, pads and filled zones of the motor net on that layer.

| Item | TA6586 HEAD | TA6586 round 5 | DRV8874 HEAD | DRV8874 round 5 |
| --- | --- | --- | --- | --- |
| C11 side, position | B (156.2, 94.9) | **F (148.6, 93.1)**, rot 90, + pad toward the drivers | B (150.7, 91.9) | **F (150.7, 93.1)**, rot 90 |
| C11 vias BAT_SYS / GND | 4 / 2 | 4 / 2 | 4 / 2 | 4 / 2 |
| C13 side, position | B (167.9, 94.9) | **F (162.3, 93.1)** | B (164.6, 91.9) | **F (162.0, 93.1)** |
| C13 vias BAT_SYS / GND | 4 / 4 | 4 / 2 | 4 / 4 | 5 / 3 |
| C14 | B, 470 uF | **unchanged: B, 470 uF** (see below) | B, populated | **DNP**, moved on B to (164.6, 91.9), out of the motor area |
| OUT2 neck (U6.10 / U7.10) | n/a (DIP-8) | n/a | 0.30 mm, 1 via each | **0.45 mm** straight exit, flare zone, **2 vias** (0.8/0.4) each; 0.2 mm to pin 9 kept |
| Motor connectors | JST XH 2.5 mm | **2 x PTH 1.3/2.4 mm, 5.0 mm pitch**, y 115.6; M2 147.55/152.55, M1 159.65/164.65 | JST XH, M1 y 115.6 / M2 y 106.6 | **2 x PTH**, both y 115.6; M2 146.5/151.5, M1 160.4/165.4 (symmetric about 155.95) |
| Contact copper F / B, mm² (left motor out 1) | U6_7: 9.0 / 49.8 | U6_7: **37.8 / 74.9**, 7 vias | M_L_1: 17.0 / 3.3 | **43.1 / 38.6**, 6 vias |
| (left motor out 2) | U6_5: 48.7 / 8.4 | U6_5: **86.0 / 53.4**, 10 vias | M_L_2: 4.1 / 30.8 | **59.6 / 65.4**, 8 vias |
| (right motor out 1) | U7_7: 9.0 / 48.0 | U7_7: **22.3 / 71.7**, 4 vias | M_R_1: 20.9 / 3.3 | **47.2 / 37.6**, 6 vias |
| (right motor out 2) | U7_5: 50.5 / 8.4 | U7_5: **88.5 / 38.2**, 9 vias | M_R_2: 4.1 / 30.8 | **51.8 / 57.1**, 8 vias |
| Outer GND pour | F and B | F and B; U6.3/U7.3 spokes **0.8 mm** (pad override, thermal kept) | none | **F.Cu GND pour**, 25 stitching vias, rule area over the INA237/R4 Kelvin block and U13 |
| Teardrops | none | 156 (vias and THT pads, not on motor nets or IC pads) | none | 167 (same rule) |
| Tracks / vias total | 1979 mm / 147 | 1994 mm / 188 | 2168 mm / 156 | 2094 mm / 214 |
| Tall parts on the bottom | C11, C13, C14 cans (10.5 mm) | **C14 can only** | C11, C13, C14 cans | **none** (C14 is DNP, not fitted) |

Flat parts left on the bottom:
- TA6586: 0603/0805 passives, SOT-23/SOT-23-5, U17 TSSOP-14, JP1/JP2, test pads.
- DRV8874: the same kinds of parts, plus D1 SMBJ15A (SMB).
- Both boards: THT pin ends.

## C14 outcome per board

- **DRV8874: DNP.** Done everywhere:
  - schematic `(dnp yes)` and `(in_bom no)`;
  - PCB footprint `SetDNP(True)` and excluded from BOM, still in the position file;
  - `gen_rev21_schematic.py`: `parts["C14"]["dnp"] = True` for DRV8874.

  Bulk capacitance is now 2 x 470 uF on top. Its pads stay connected on the bottom, so the part can be fitted later without layout work.
- **TA6586: not moved. It is still the 470 uF can on the bottom; no clean top placement was found.** I tried the only 8 mm slot, between U15 and DP0 (centre 134.95, 91.8, `CP_Elec_8x10`):
  - The KiCad 10 `CP_Elec_8x10` courtyard is 8.89 x 10.59 mm, not 8.6. It fits between the U15 courtyard (x 130.3) and the DP0 courtyard (x 139.6) with only 0.2 mm on each side.
  - The + pad sits between the `+5V` trunk (y 86) and four sensor lines (`SEN_FC_OUT`, `SEN_FL_OUT`, `SEN_FR` on F, `3.3V`/`SEN_FL_OUT` on B). **No BAT_SYS via fitted next to the + pad (0 of 3 placed)**, and the `AIN_R_5V` reroute failed.
  - `BAT_SYS` is not under that slot. It would need a new In2 BAT_SYS strip of about 14 x 2.5 mm through the logic area. That strip replaces In2 GND under the B.Cu sensor and level-shifter lines (U17, U21, Q1).
  - The can would stand 0.5 mm from the `5V_SEN` socket body [U, cable access].

  That trial is in `PCB/.work/round5/ta/c1`/`c2` and was dropped.

  **Owner decision needed for TA6586 C14:**
  1. DNP, as on DRV8874. 940 uF stays. The power review already found the stall ripple above the rating of three caps, so this needs a recorded decision.
  2. Keep it on the bottom as the only tall bottom part.
  3. Force the 8 mm slot with the In2 strip and a rip-up of the sensor fan-out (one more round, EMC cost above).

  Generator and schematic for TA6586 C14 are unchanged.

## New footprint

`PCB/MiniSumo_Motor.pretty/Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm.kicad_mod`:
- two plated holes at (0, 0) and (5.0, 0); drill 1.3 mm, pad 2.4 mm. Pad 1 is a rounded square (pin 1 mark), pad 2 is round.
- annular ring 0.55 mm (rule: at least 0.2 mm). Hole to hole 3.7 mm (rule: at least 0.45 mm). Copper gap between pads 2.6 mm.
- courtyard 8.4 x 3.4 mm; F.Fab outline; a 0.15 mm silk bar left of pad 1.

The hole and pad sizes are the owner-approved numbers. **They are not checked against a BT2.0 or XT30 datasheet [U].** A 1.3 mm hole takes AWG 20 stranded wire (about 0.9 to 1.0 mm over the strands).

Schematic fields for M1/M2 on both boards: Footprint `MiniSumo_Motor:Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm`; MPN, Manufacturer, LCSC and Description empty. Pin names and nets are unchanged.

## Nets rerouted [M]

Length in mm and vias, HEAD to round 5.

**TA6586**

Rerouted by the grid router after the can and motor-pad moves:

| Net | Length | Vias |
| --- | --- | --- |
| `LINE_L` | 79.5 → 117.0 | 2 → 2 |
| `BIN_R_5V` | 54.7 → 75.2 | 3 → 7 |
| `SDA` | 137.9 → 152.1 | 6 → 6 |
| `AIN_L_5V` | 32.9 → 26.8 | 1 → 2 |
| `START` | 103.4 → 103.7 | 3 → 6 |
| `SCL` | 134.0 → 131.2 | 5 → 5 |
| `LINE_R` | 72.4 → 70.0 | 0 → 0 |
| `3.3V` | 233.7 → 234.6 | 5 → 5 |

Other changes:
- `BAT_SYS`: old bottom cap stubs and 12 vias removed, plus a 0.4 mm staircase from U6.4 to the old C11. Cap vias are new.
- `GND`: cap vias added.
- Motor nets `U6_5`, `U6_7`, `U7_5`, `U7_7`: contact zones and vias added; the 2.6 mm trunks are unchanged.

**DRV8874**

| Net | Length | Vias |
| --- | --- | --- |
| `3.3V` | 329.5 → 296.9 | 7 → 8 |
| `LINE_L` | 48.5 → 66.2 | 1 → 1 |
| `LINE_R` | 54.5 → 53.4 | 1 → 1 |
| `SCL` | 105.8 → 90.3 | 5 → 7 |
| `BAT_SYS` | 63.7 → 48.3 | 22 → 21 |
| `GND` | 128.9 → 124.1 | 55 → 85 (stitching and cap vias) |

The motor nets `M_L_1`, `M_L_2`, `M_R_1` and `M_R_2` are redrawn: 2.0 mm F.Cu trunks with 0.45 to 1.0 mm steps at OUT1, plus contact zones on F and B.

Reroutes are grid-router staircases (0.1 mm grid, 0.2 mm width, 0.2 mm clearance), not hand-smoothed. The worst detour is `LINE_L` on TA6586: +37.5 mm for an analog line-sensor signal. I tried 12 routing orders; this was the best complete one.

## Method

1. `stage1.py`:
   - remove the old cap stubs;
   - move C11 and C13 to the top; swap M1/M2 to the new footprint and move them;
   - rip only the other-net copper that touches the new pads.
2. `stage2.py`:
   - cap vias (0.8/0.4) with 0.8 mm stubs, placed outside the can body where possible. BAT_SYS vias only inside the In2 BAT_SYS pour; none above y 87.3, to keep the header GND thermals whole;
   - prune the dangling chains of the ripped nets;
   - reconnect with the grid router; several orders tried, the best kept.
3. `fix.py` / `loopfix.sh`: drop dangling vias and tracks, and re-route clearance offenders with 0.22 mm clearance.
4. Motor zones (`ta/stageM.py`, `drv/stageM.py`):
   - priority 1, clearance 0.25, min width 0.25, solid connection, islands removed;
   - placed at the driver end and the pad end, on both F and B;
   - via arrays only where both layers fill;
   - zones kept out of the DIP pin row with U6.3/U6.4 (TA6586) and 1 mm from the HTSSOP pins (DRV8874).
5. Teardrops (`drv/stageT.py`, used for both boards): straight teardrop zones on vias and THT pads, for tracks no wider than 0.65 x the pad diameter. Not on motor nets, IC pads or fine-pitch pads. pcbnew Python does not expose the teardrop type, so the zones are tagged `(attr (teardrop (type padvia)))` in the file text. A later GUI "refill teardrops" may regenerate them.
6. Silk (`ta/stageS.py`, `ta/stageS2.py`, `drv/stageS.py`):
   - DP0 module outline: the pieces now under or crossing the cans are cut (inner line at x 144.24 on TA6586 / 145.35 on DRV8874, top edge, bottom edge gaps at the can "+" marks).
   - The DP0 text "128x32 OLED 0.91" SSD1306" moved to F.Fab, because the cans cover it.
   - TA6586: the DP0 pin legend "D C + -" moved 4.2 mm left, to the free side of the DP0 pins.
   - C11/C13 refs centred in the cans; C32 ref horizontal at (169.8, 93.4).
   - M1/M2 footprint refs hidden. The board texts M1/M2 label them: unchanged on TA6586, re-centred on DRV8874.
   - The owner's TSOP labels and the rest of the round-4 silk are untouched.

## Could not be done, or done differently

- **TA6586 C14 on top:** not placed (above).
- **Can positions differ from the plan:**
  - TA6586: C11 148.6 instead of 147.6, and C13 162.3. At 147.6 the + pad left room for only 2 BAT_SYS vias inside the In2 pour (edge at x 146).
  - DRV8874: C11 150.7 and C13 162.0. At 147.6 the + pad covered the R18.2 GND tie via and the MOTOR_EN via, and the MOTOR_EN reroute detoured more than 70 mm.
- **Vias under the can bodies:** on DRV8874 most can vias, and on TA6586 none, are under the can body between the pads. They need tenting [U, fab tenting setting not checked].
- **3.3V widening:** skipped on both boards (optional, no free corridor without re-routing).
- **TA6586 U7_7:** contact copper is smaller (F 22.3 mm²) because `SCL` and `AIN_R_5V` cross that area on F.Cu.
- **Not re-checked in this round:**
  - current density and temperature of the new zones;
  - EMC effect of the larger motor-node copper (about 6.5 mA/cm² displacement current per the earlier estimate [C]);
  - DRV8874 thermal effect of the F.Cu pour [U].

## Earlier claims that are now stale

- `2026-12-21-owner-remarks-opus-review.md`:
  - "all three cans on the bottom";
  - the JST XH current question (XH removed);
  - DRV8874 "no outer pours" and "OUT2 neck 0.3 mm";
  - the free-area figures under DP0 (now used).
- `2026-12-20-rev21-drv8874-routing.md`:
  - round 4 "R1 not done";
  - the power copper audit table (motor nets, OUT2 neck, BAT_SYS/GND via counts) and the current-check table;
  - the bulk cap distances ("C14 about 8 mm");
  - JST M1/M2 positions;
  - "no outer pours";
  - track and via totals.
- `2026-12-20-rev21-ta6586-routing.md`:
  - can via counts and positions;
  - motor outputs "0 vias";
  - U6.3/U7.3 spoke widths (now 0.8 mm override);
  - total length and vias (1977 mm / 147);
  - SDA position at the M1 trunk (R6 note).
- `2026-12-21-power-emc.md`:
  - bulk-cap section: cans on top; DRV8874 now 940 uF;
  - R1 (OUT2 neck) is addressed but needs re-check;
  - R2/R3 GND via counts.
- `2026-12-21-final-verification.md`: DRC results, file hashes and the BOM/CPL. C11/C13 changed side, DRV8874 C14 is DNP, M1/M2 have no MPN.
- `2026-12-21-silk-cleanup.md`: DP0 silk pieces changed.
- `fab/` package, `assembly/CPL_rotation_audit.md`, panel and Gerbers: all must be regenerated:
  - CP_Elec top/bottom rotation rule and polarity for C11/C13;
  - the DRV8874 C14 DNP;
  - M1/M2 hand-soldered.

## Next steps (not done here)

1. Owner decision on TA6586 C14.
2. Power/EMC delta review of the motor zones and the DRV8874 GND pour.
3. Independent verification.
4. Panel rebuild, strict panel DRC, BOM/CPL regeneration and rotation audit.
