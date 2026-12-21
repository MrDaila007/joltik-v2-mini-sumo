# Round 5 independent verification (git HEAD 329ea02)

21 December 2026. Verification role, read-only. No board, schematic, panel, footprint or fab file was edited (`git status` still shows only the untracked `panel/`, `boards/DRV8874/.history/` and the older `raw-2026-12-21-final/`). DRC and ERC ran in place with output sent to `PCB/.work/r5v/` (git-ignored). Strict runs used copies of the `.kicad_pro` with tighter silk and warning severities. Scripts and raw JSON: `PCB/.work/r5v/` (`a1.py` to `a17.py`, `*/drc.json`, `*/erc.json`, `strict_*/`). Tools: KiCad 10.0.9 `kicad-cli` and `pcbnew` via `source scripts/pcb-env.sh`.

Labels: **[M]** measured on the files, **[C]** calculated from measured numbers, **[U]** unverified. No datasheet numbers were used or invented in this report.

## Verdicts

| Object | Verdict |
| --- | --- |
| TA6586 board (design) | PASS for fabrication rules. Two items to decide or fix (F1 export fills, F3 LINE_L route). C14 DNP is an owner decision, recorded. |
| DRV8874 board (design) | PASS for fabrication rules. Same F1. The DRV8874 chips themselves are not ordered (hand-solder later). |
| Panel (design) | PASS (current: matches both boards 1:1, see below). |
| Export package `PCB/fab/` | **BLOCKING: stale** (Gerbers/zip/BOM/CPL from 11:05 to 11:24, before round 5). Must be regenerated, and the export MUST refill zones (F1). |

There is no new fabrication-rule violation from round 5. The blocking items are all about the export, not the copper.

## 1. ERC / DRC results [M]

| Check | TA6586 | DRV8874 | Panel |
| --- | ---: | ---: | ---: |
| ERC errors / warnings | 0 / 0 | 0 / 0 | n/a |
| DRC errors | 0 | 0 | 0 |
| Unconnected | 0 | 0 | 0 |
| Schematic parity | 0 | 0 | not run (panel has no schematic) |
| Warnings | 9 `lib_footprint_mismatch` (imported TSOP/headers/OLED/XT30/RP2040/HC-06 and R4 2512, all older than round 5) | same 9 | 2 `lib_footprint_mismatch` (R4, R104) plus 42 `lib_footprint_issues` |

Command: `kicad-cli pcb drc --format json --severity-all --schematic-parity --all-track-errors --refill-zones` (panel without parity), and `kicad-cli sch erc --severity-all`.

- The panel `lib_footprint_issues` come only from the panel project having no `fp-lib-table` (libraries `MiniSumo_Motor` and the imported library are "not in the configuration"). They are a configuration artefact, not a geometry problem. The same appears for any copy of a board without its lib table.
- Strict run, copies of each board and the panel: silk clearance 0.15 mm, and `silk_over_copper`, `silk_overlap`, `silk_edge_clearance`, `text_height`, `text_thickness`, `hole_to_hole`, `copper_sliver`, `isolated_copper`, `starved_thermal`, `track_dangling`, `via_dangling` raised to error. Result: **0 findings** on TA6586, DRV8874 and the panel (only the same library warnings).
- Pcbnew bounding boxes: 65 (TA6586) and 64 (DRV8874) silk text items, all of them inside the outline, all at least 1.0 mm high and 0.15 mm thick [M]. The panel has no silk text outside the panel outline either.
- One silk graphic outside the outline, on both boards and the panel: the U15 (RP2040-Zero) outline line at x 104.98 to 105.18, y 93.5 to 101.3, which lies 0.9 mm left of the board edge (x 106.08). It is also present in the round-4 board (`4319d63`), so it is not new. It is a line, not text, and the fabricator clips silk to the outline. Cosmetic, accepted. [M]
- Board DRC and silk: the project `min_silk_clearance` is 0.0 and several silk rules are only warnings in the saved `.kicad_pro`. Round 5's "strict silk check" therefore needs the tightened copy that I used. I reproduced it, 0 findings.

## 2. Fabrication rules (`docs/fabrication-rules.md`) [M]

| Rule | Result |
| --- | --- |
| Track/space 0.15 min, 0.2 used | DRC clean (`--all-track-errors`). Smallest track in the added copper is 0.2 mm. |
| Via 0.7/0.3, power 0.8/0.4, annular 0.2 | Only two via types on both boards: 0.7/0.3 and 0.8/0.4 (annular 0.2 and 0.2). DRC clean. |
| Hole to hole 0.45 | DRC (strict, as error) clean. |
| Copper to edge 0.7 | DRC clean (error severity). M1/M2 pads: copper to the nearest edge (bottom) 3.553 mm. |
| Mask bridge | DRC `solder_mask_bridge` is an error, clean. |
| Silk 1.0 mm text | clean, see above. |
| Tenting | Board setup tenting front and back both "yes". Vias outside pads are tented. [M] |
| Mask expansion | `pad_to_mask_clearance` 0, so the M1/M2 mask openings are exactly 2.4 mm (flush with the pad). Default for the rest of the board, not new. Whether the fabricators add their own expansion is [U]. |

Vias in a pad (reflow wicking risk) [M]:
- DRV8874: C13 pad 2 (GND) has one 0.8/0.4 via inside the pad (162.5, 87.5). Not tented because it is in a pad opening. **Low**, it is a GND via on a can pad; solder wicking is possible but the can has a second GND pad with the same net [C]. No other via in the C11/C13 pads on either board.
- DRV8874 pad 17 of U6 and U7 (thermal pad): 8 vias each, in the pad. Same as round 4 (the earlier report already carried this as an accepted via-in-pad risk). The fab answer is still missing [U].

### Teardrops [M]

- File text: 156 (TA6586) and 167 (DRV8874) teardrop zones; the panel has 323 (the sum). Each carries `(attr (teardrop (type padvia)))`, priority 20, `connect_pads yes (clearance 0.2)`, a four-point polygon, and **no stored filled polygon**.
- pcbnew loads them as teardrop areas (`IsTeardropArea()` true for all). After a refill they fill 156/156 and 167/167 (area 0.27 to 2.0 mm²), so the hand-inserted syntax is legal for KiCad 10 and the DRC with refill (0 errors) is the proof that none of them breaks clearance, mask bridge or edge rules.
- They are on vias and THT pads only, never on IC pads, and not on the motor nets (no `U6_5`, `U6_7`, `U7_5`, `U7_7`, `M_L_*`, `M_R_*` zones in the list).
- Teardrops sit on the BAT_IN and INA_INN tap vias (DRV8874: BAT_IN at (175.9, 99.3) and (182.5, 98.0), INA_INN at (182.3, 101.1) and (184.2, 98.1)). They are the same net as the tap and 0.3 to 0.5 mm² small. See finding F4 for why this matters.

## Findings

### F1 (BLOCKING for the export, not for the design). The saved boards carry no zone fills for teardrops and, on DRV8874, for the new copper [M]

- TA6586: all 156 teardrop zones have no `filled_polygon`, the other 29 copper zones are filled.
- DRV8874: all 167 teardrop zones are unfilled, and so are the **motor polygons (10 zones: `M_L_1/2`, `M_R_1/2`, F and B plus the extra prio-2 pieces) and the new F.Cu GND pour**. Only the 4 inner BAT_SYS/GND zones are stored filled (pcbnew `IsFilled()`: false for those 11 outer zones, true for the inner ones). The DRC runs with `--refill-zones`, which hides it.
- `scripts/export_fab.sh` calls `kicad-cli pcb export gerbers` **without `--check-zones`** (that option exists in this kicad-cli). A Gerber export from the saved file would then plot no teardrops and, on DRV8874, **no motor polygons and no top GND pour** [C: Gerber plotting uses the stored fills]. That would delete the very contact area round 5 added.
- Fix: refill all zones in the GUI/pcbnew and save, or export with `--check-zones`, and then compare the plotted outer copper to the DRC image. This also applies to the panel export and to the drill/position files (unaffected).
- Round 5 itself says the panel and the Gerbers must be regenerated. This finding says how not to regenerate them.

### F2 (BLOCKING for the order). `PCB/fab/` is stale [M]

- `fab/gerber_*`, the three zip files and `fab/assembly` are dated 21 December 11:05 to 11:24; the boards are 20:36 (DRV8874) and 20:59 (TA6586). C11/C13 side, the C14 DNP, M1/M2 and the polygons are all missing from them. The rotation audit for top CP_Elec (now six cans: four on top, two DNP on the bottom) and the CPL/BOM must be redone.
- M1/M2 are in the BOM with empty MPN/LCSC and not DNP (both boards) [M]. They are through-hole wire pads that the owner will fill by hand. A BOM row without an LCSC number makes the fabricator's BOM check stop, and a through-hole part in the CPL is not wanted. Mark both as `exclude from BOM` / excluded from position files (or DNP) before export. **Medium.**
- C14 (both boards): DNP and excluded from the BOM in schematic and PCB, parity clean. It is still in the position file (not excluded from pos files) [M]. A CPL line for a part that is not in the BOM is usually ignored but some fabricators flag it; exclude it from the position file as well. **Low.**
- Panel is current: 402 vias (188 + 214), 2273 tracks (1202 + 1071), 372 zones (185 + 187), 323 teardrops, M1/M2/M101/M102 with the new footprint, C14/C114 DNP [M]. The panel was built at 20:59:47, after the last board edit (20:59:37).

### F3 (MEDIUM, accepted-risk candidate). TA6586 `LINE_L` is now 117.0 mm and passes under the INA237 shunt R4 on B.Cu [M]

- It is an analog line-sensor signal. New B.Cu route: via (173.7, 99.4), then B.Cu (173.9, 102.5) to (173.9, 104.2) to (176.3, 106.6) to (176.2, 110.8), more segments to (175.3, 111.7) ... (174.4, 100.2). Segments pass under R4 (F.Cu, centre 176.5, 105.4; pads at x 173.5 and 179.5) between its pad columns. DRV8874's `LINE_L` is 66 mm and does not go there.
- Effect [U]: coupling of shunt-current transients into an ADC line. I did not simulate it, and the sensor-side filter is not evaluated here. Nothing in DRC or parity catches it.
- Suggested handling: either accept, or reroute `LINE_L` away from the R4 pads, or check the line sensor reading with the motors under load at bring-up. The rework report itself flagged the +37.5 mm detour.
- The previous reroute also added acute-angle spots: new on TA6586 only `LINE_R` (16 degrees at (119.0, 105.0), 0.2 mm track). The other 19 acute-angle joints (down to 0 degrees, back-tracks of the same net) exist in round 4 as well. DRV8874: 13, same as round 4. [M] **Low.**

### F4 (INFO). INA237 Kelvin taps: unchanged [M]

- Track/via/pad diff of round 4 (`4319d63`) against HEAD for the nets `BAT_IN`, `INA_INP`, `INA_INN`, `SW_BUCK`, `BST_BUCK`: identical on both boards (counts 33/16/21/7/4 TA6586 and 72/17/11/9/4 DRV8874, nothing added or removed).
- `BAT_SYS` inside x 168 to 187, y 90 to 115: DRV8874 identical (32 items). TA6586: three BAT_SYS vias removed, at (170.2, 99.0), (169.7, 97.6), (169.8, 100.4); these were the old C13 stitching, they are 6 mm west of the C33 to U18 link and of R4, nothing added.
- Connectivity test with R4 deleted (pcbnew connectivity): the `BAT_SYS` tap (R6.1) and the `INA_INP`/`INA_INN` taps (R5.2, U19.10; R6.2, U19.9) are separate islands, same as in round 4. The `BAT_IN` tap (R5.1, U19.8) is connected to the load trunk (XT30U.1, C15.1, R1.1, TP10.1) when R4 is deleted, in round 4 **and** HEAD alike. That is the documented caveat from the final verification (the stub starts inside the pad where the trunk overlaps), not a regression.
- The teardrops on the tap vias are the same net as the tap and are 0.3 to 0.5 mm² each. A teardrop that overlapped load copper would merge islands without a clearance error (same net), so the connectivity test above is the real check, and it shows the same islands as before the teardrops. [M]
- Tap geometry was not changed by the polygons: DRV8874's top GND pour is excluded from the INA237/R4 block by the rule area (checked: the BAT_IN/INA taps have no GND zone fill on F.Cu in the tap area, DRC clean).

### F5 (INFO). Previous blocking items re-judged

| Item | Result |
| --- | --- |
| INA237 Kelvin taps | Unchanged, see F4. |
| C33 to U18 link (`BAT_SYS`, DRV8874 and TA6586) | C33 (176.5, 94.6) and U18 (175.5, 91.5) pads and the `BAT_SYS`/GND copper in x 168 to 187, y 84 to 112 unchanged apart from added GND stitching vias on DRV8874 at (168.5, 87.5), (171.5, 87.5), (174.5, 87.5), (180.5, 84.5), (183.5, 87.5). C32/C35/C36 positions unchanged. Not re-simulated. [M] |
| DRV8874 OUT2 necks | U6 pad 10 (`M_L_2`): 0.45 mm F.Cu from the pad centre (152.2, 107.125) to (153.05, 107.125), then flare to a 0.8 mm track through via (153.4, 108.65) to the 2.0 mm trunk, plus a second via (154.25, 107.85). U7 pad 10 mirrored, vias at (166.7, 108.65), (167.55, 107.85). Neck 0.3 mm in round 4 and 0.45 mm now [M]. Pad pitch 0.65 mm, pad height 0.45 mm, so a 0.45 mm neck equals the pad width and leaves 0.2 mm to pad 9 (DRC clean). Neck about 0.85 mm long, ratings of the motor current are not in this report [U]. |
| Pad 17 vias (U6, U7 thermal pad) | 8 vias inside each pad, same as round 4. Unchanged. |

### F6 (LOW). C11/C13 on top under the OLED [M] / [C]

- Both boards: `CP_Elec_10x10.5`, top, rotation 90, 470 uF 25 V LCSC C3445246. DNP: false. TA6586 C11 (148.6, 93.1), C13 (162.3, 93.1). DRV8874 C11 (150.7, 93.1), C13 (162.0, 93.1).
- Polarity: pad 1 (BAT_SYS) at y 97.3, pad 2 (GND) at y 88.9. KiCad `CP_Elec` pad 1 is the positive pad; schematic parity is clean, so the net on pad 1 is BAT_SYS = plus [M, with the footprint convention taken from the library].
- Courtyard gaps to the nearest top-side footprints (bounding-box gap, DRC `courtyards_overlap` is an error and clean): TA6586 C11 0.53 mm to 3.3V_SEN/5V_SEN headers, 1.17 to DP0; C13 0.31 mm to C32, 1.03 to START_MODULE. DRV8874 C11/C13 0.21 mm to each other (cans 11 mm courtyard, about 1.3 mm between the bodies [C]); C13 0.61 to C32; both 0.53 to 3.3V_SEN. No overlap. 0.2 to 0.3 mm courtyard gaps are tight for hand rework but legal.
- Height: footprint 10.5 mm, owner-measured display stack 11 mm, so 0.5 mm nominal margin. The can height tolerance and the real part height for the KNSCHA FZ470UF25V90RV0113 are **[U]** (no datasheet in `docs/datasheets`, the Panasonic FK datasheet is a different part). If the can is up to 0.5 mm taller than the footprint it touches the display; the owner's insulating tape is the mitigation already planned. Recommend measuring one real can before the order.
- Vias: BAT_SYS and GND vias within 7 mm of each can are listed in the script output (`a3.py`). Counts within the can square: TA6586 C11 7 vias under the body (GND 2, BAT_SYS 1, others signals), C13 5; DRV8874 C11 11 (BAT_SYS 3, GND 3), C13 10 (BAT_SYS 6, GND 3). Several vias under the can body are signal vias; they are tented so there is no contact to the sleeve [C].
- Bottom side: with C14 DNP the bottom has no tall part on either board. The DNP C14 footprint sits there (TA6586 at (179.6, 94.9), DRV8874 at (164.6, 91.9)); with C14 fitted later it would be the only tall part, as planned.
- C14 DNP on TA6586 is an owner decision (no current limit). The 2S-only note and the missing clamp (power review finding 3) remain the owner's and the power reviewer's topic, not re-judged here.

### F7 (PASS). New wire-pad footprint and M1/M2 [M]

`MiniSumo_Motor:Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm`: two plated holes, drill 1.3 mm, pad 2.4 mm (pad 1 rounded rectangle, pad 2 round), pitch 5.0 mm, front mask opening equal to the pad (expansion 0), courtyard 8.4 x 3.4 mm.
- Annular ring (2.4 - 1.3) / 2 = 0.55 mm, rule 0.2 mm. Hole to hole 3.7 mm (rule 0.45). Pad copper gap 2.6 mm.
- Hole 1.3 mm is far above any drill minimum I saw in the rules. The smallest hole on the boards is 0.3 mm (vias), unchanged.
- Distances to the outline (outline x 106.081 to 186.08, y 82.301 to 120.353), pad centre to each edge, left / right / top / bottom (mm):

| Board | Pad | Net | Position | L | R | T | B | Copper to edge | Hole wall to edge |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TA6586 | M2.1 | U6_7 | 147.55, 115.6 | 41.47 | 38.53 | 33.30 | 4.75 | 3.55 | 4.10 |
| TA6586 | M2.2 | U6_5 | 152.55, 115.6 | 46.47 | 33.53 | 33.30 | 4.75 | 3.55 | 4.10 |
| TA6586 | M1.1 | U7_7 | 159.65, 115.6 | 53.57 | 26.43 | 33.30 | 4.75 | 3.55 | 4.10 |
| TA6586 | M1.2 | U7_5 | 164.65, 115.6 | 58.57 | 21.43 | 33.30 | 4.75 | 3.55 | 4.10 |
| DRV8874 | M2.1 | M_L_1 | 146.5, 115.6 | 40.42 | 39.58 | 33.30 | 4.75 | 3.55 | 4.10 |
| DRV8874 | M2.2 | M_L_2 | 151.5, 115.6 | 45.42 | 34.58 | 33.30 | 4.75 | 3.55 | 4.10 |
| DRV8874 | M1.1 | M_R_1 | 160.4, 115.6 | 54.32 | 25.68 | 33.30 | 4.75 | 3.55 | 4.10 |
| DRV8874 | M1.2 | M_R_2 | 165.4, 115.6 | 59.32 | 20.68 | 33.30 | 4.75 | 3.55 | 4.10 |

  Corner arcs have radius 3 mm and are far from these pads. Nearest edge is the bottom edge, 4.75 mm from the pad centres.
- The corner-to-corner span: each connector pair is 5.0 mm, the gap between M2.2 and M1.1 is 7.1 mm centre-to-centre on TA6586 and 9.0 on DRV8874 (copper to copper 4.7 and 6.6 mm [C]). All four pads of a board lie on y 115.6, so the lead lengths are comparable as the owner asked.
- Schematic fields: both boards, M1/M2 footprint field is the new one. MPN, LCSC and Manufacturer empty (see F2).
- Fit of the wire: a 1.3 mm hole takes bare stranded copper up to the 0.5 mm² (about 0.8 mm bare strand bundle [C]); an insulated 0.5 mm² wire does not go through. **Whether a BT2.0 or XT30 pin fits a 1.3 mm hole is [U].** The XT30U datasheet in `docs/datasheets/AMASS-XT30U-spec.pdf` is for the board connector, not for the wire plug. Fabricator drill tolerance for a plated 1.3 mm hole was not checked [U].

### F8 (INFO). New copper polygons and zones [M]

After an in-memory refill (pcbnew `ZONE_FILLER`) every outer motor polygon fills as one piece; no motor zone splits into several islands (one outline each; DRV8874's small prio-2 pieces are 3.9 mm², one outline each).
- TA6586 motor zones: eight F and eight B pieces, 10.8 to 41.4 mm² each [M]; the round-5 table matches (for example U6_5 F 36.8 + 33.3, B 26.9 + 26.6).
- DRV8874 motor zones: F 41.1 / 55.0 / 47.2 / 45.4, B 37.5 / 38.2 / 56.6 / 65.1 mm².
- GND F.Cu on DRV8874 refills into 19 pieces (1.5 mm² and larger), island removal mode 0 (always remove) and strict DRC `isolated_copper` as error: 0. TA6586 GND F/B refills into 24/21 pieces, In2 GND 30 pieces (smallest 0.38 mm²): DRC clean, strict clean. The small pieces are kept only if they touch a via or pad [C: island removal mode 0].
- Copper to edge on the new polygons is covered by the 0.7 mm DRC rule (clean). I did not extract the minimum edge distance of every zone separately.
- Hole clearance, slivers (`copper_sliver` as error), starved thermals (`starved_thermal` as error): 0.
- GND stitching: DRV8874 has 25 new GND vias for the F.Cu pour; GND via total 85 [M, per the round-5 table]. I did not test the pour for fences or antenna slots; the strict DRC shows no isolated copper.
- Not verified here (the rework report also lists them as not re-checked): current density of the motor trunks and zones, thermal effect of the F.Cu GND pour on the DRV8874, and EMC of the larger switching-node copper [U].

## 5. Schematic to PCB parity [M]

- Parity (KiCad `--schematic-parity`): 0 issues on both boards. Reference, value, footprint and net names agree for all parts.
- C14 on both boards: schematic `(dnp yes)`, `(in_bom no)`, PCB `dnp = true`, excluded from BOM, LCSC field empty, MPN EEE-FK1E471P. C11/C13 on both boards: populated, LCSC C3445246, MPN FZ470UF25V90RV0113.
- M1/M2: new footprint on both sides (see F7).

## Final status

Design: no blocking fabrication-rule violation on either board or the panel.

Blocking before the order:
1. Export zones refilled and saved (or `--check-zones`), else Gerbers lose the teardrops, and on DRV8874 the motor polygons and top GND pour (F1).
2. Regenerate `PCB/fab/` Gerbers, drill, BOM, CPL and the rotation audit; mark M1/M2 (and C14 in the position file) as not placed (F2).
3. Re-check the Gerber preview on the fabricator's viewer for the six cans and the D101/TSOP polarity, as in the last review.

Accepted risks, owner to confirm: `LINE_L` route under R4 (F3); can height margin of 0.5 mm nominal with the part height [U] (F6); C13 pad GND via in pad on DRV8874 (low); pad-17 vias in pad (carried over); wire-pad hole 1.3 mm versus BT2.0/XT30 pins [U] (F7).
