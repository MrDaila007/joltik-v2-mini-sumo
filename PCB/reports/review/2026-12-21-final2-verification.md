# Final 2 verification, Joltik V2 Rev 2.1 (after rounds 5 and 6, regenerated fab package)

21 December 2026. Verification role, independent, read-only. Nothing in `boards/`, `panel/`, `fab/` or any schematic was edited. Git HEAD 26425c1; `git status` before and after: only `boards/DRV8874/.history/` and `panel/` untracked (unchanged).

Labels: **[M]** measured by me from files or tool output, **[C]** calculated, **[U]** unverified / not checkable here.

Scratch: `PCB/.work/final2/` (copies of both boards, schematics, panel; pcbnew dumps `ver/*.json`; scripts `dump.py`, `m3..m9.py`, `g1..g4.py`, `mask.py`, `silk*.py`, `cplchk.py`, `lcsc.py`). Gerbers were parsed with gerbonara 1.5.0 in a venv in `/tmp/final2venv`. The `.work/*.pretty` symlinks were added so the scratch project finds the footprint libraries.

## Verdicts

| Item | Verdict |
| --- | --- |
| TA6586 board (2S only) | **PASS, no blocking finding.** Round 6 claims reproduced. Accepted risks below. |
| DRV8874 board | **PASS on all gates run.** DRV8874 drivers are not factory placed (hand list). Accepted risks below. |
| Panel `panel/MiniSumo_panel.kicad_pcb` | **PASS** on DRC and on a strict rerun with the board rules. Not tracked in git (blocking for traceability, see B1). |
| Fab package `fab/` | **PASS for files, with 1 process blocker (B1) and several stale documentation items.** Gerbers, drills, outline, BOM/CPL are consistent with the boards. Still a draft: nothing was checked in a fabricator viewer. |

### Blocking (before ordering)

- **B1. `panel/` is untracked in git [M].** The Gerbers were made from a work copy (`fab/.work/panel6/`, hash 24ff00bb...) whose only differences from `panel/MiniSumo_panel.kicad_pcb` are a stackup block and the aux origin line [M: diff 19 lines]. The panel file (hash 158be9c7...) exists only in the working tree. Commit it (and the work-copy recipe or the stackup) or the export cannot be reproduced from git. This is the only item I would call blocking; it is a process issue, not a design defect.

### Accepted risks / non-blocking

- A1. TA6586 is 2S only, no clamp, no current limit (owner decisions; "2S ONLY" is on the bottom silk).
- A2. Motor tracks sit 0.20 mm from adjacent DIP pin pads and 5 V logic pins inside the driver footprint [M, min gap motor copper to other nets F.Cu 0.204 BAT_SYS, 0.207 AIN_L_5V; B.Cu 0.200]. This is the DIP pitch, not a zone clearance. The 1.0 mm clearance applies to the 8 motor zone fills only (see section 2).
- A3. Short B.Cu pieces of SCL/SDA/START/LINE_R overlap the In2 BAT_SYS pour edge (details in section 2).
- A4. Pad 17 vias-in-pad on U6/U7 and U106/U107: open vias under the exposed pad (fab question, drivers are hand soldered).
- A5. A logo bitmap on the top silk made of 64 `gr_poly` per board with micro polygons down to 0.014 x 0.022 mm [M, bounding boxes], below any fabricator's silk resolution; expect the fab to drop or smear them. Cosmetic.

## 1. ERC and DRC [M]

Commands (scratch copies, KiCad 10.0.9): `kicad-cli sch erc --severity-all`; `kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones` (boards); same without parity on the panel.

| Check | Errors | Warnings | Unconnected | Parity |
| --- | ---: | --- | ---: | ---: |
| ERC TA6586 | 0 | 0 | n/a | n/a |
| ERC DRV8874 | 0 | 0 | n/a | n/a |
| DRC TA6586 | 0 | 9 `lib_footprint_mismatch` | 0 | 0 |
| DRC DRV8874 | 0 | 9 `lib_footprint_mismatch` | 0 | 0 |
| DRC panel | 0 | 42 `lib_footprint_issues` + 2 `lib_footprint_mismatch` | 0 | n/a |
| DRC panel, strict (see section 5) | 0 | same 44 | 0 | n/a |

- Zero `excluded` markers in all five reports. Ignored checks per project: missing_courtyard, track_not_centered_on_via, tuning_profile_track_geometries, footprint_filters_mismatch, footprint_type_mismatch (same as the project files). `copper_sliver` and `isolated_copper` are warnings in the project and none were reported, so KiCad finds 0 slivers and 0 isolated copper islands.
- The first run without the library symlinks showed 20 extra `lib_footprint_issues` per board and 16/18 ERC `footprint_link_issues`; these are an artifact of the deeper scratch path (library tables use `${KIPRJMOD}/../../`). With the symlinks the result equals the README table. The ERC statement "not rerun" in README is now answered: 0 errors, 0 warnings.
- Panel track and via counts equal the sum of the two boards (2281 tracks, 409 vias, 366 zones) [M].
- Reminder: a clean DRC does not prove the circuit works. This report does not re-verify circuit function, symbol pinouts or footprint datasheets (done in earlier reports; the README says imported footprints were never compared with datasheets) [U].

## 2. Round 6 TA6586 claims [M] (pcbnew refill, HEAD vs 00de36a^ (round 5) vs 4319d63 (round 4))

| Claim | Result |
| --- | --- |
| 8 motor zones (U6_5, U6_7, U7_5, U7_7, F and B) have local clearance 1.0 mm | **Confirmed.** All 8 zones read 1.0; GND zones 0.2 to 0.25, BAT_SYS 0.2. |
| Zone fill keeps >= 1.0 mm from non-motor copper | **Confirmed.** Minimum distance of the filled motor zones to any other net's copper (tracks, pads, vias, GND/BAT_SYS fills) on the same layer: F.Cu 1.000 mm, B.Cu 1.000 mm (BAT_IN/BAT_SYS 1.001). Motor zone fill area F 179 mm2, B 177 mm2. |
| SCL/SDA/LINE_L/LINE_R/START keep >= 1.0 mm from motor copper | **Confirmed.** Min track gap to motor copper: SCL 1.92, SDA 1.80, LINE_L 17.0, LINE_R 1.00, START 1.20 mm; track length within 1.0 mm: 0 for all five. Min via gap: SCL 6.15, SDA 1.55, LINE_R 1.43, START 1.66 mm. Round 5 values for comparison: 0.21, 0.21, 0.74, 0.24, 0.60 mm. |
| LINE_L is one F.Cu run over In1 GND, no via | **Confirmed.** 54.3 mm on F.Cu, 0 vias, 0 B.Cu; the sampled In1 reference under it is GND (no BAT_SYS). |
| One U6_7 via removed | **Confirmed.** Motor stitching vias 30 -> 29: U6_7 7 -> 6, other motor nets unchanged. |
| INA237 Kelvin taps and buck loop unchanged vs round 4 | **Confirmed.** Diff of track segments (layer, endpoints, width), vias and pad positions, round 4 (4319d63) vs HEAD: BAT_IN 23/3/10, INA_INP 13/0/3, INA_INN 18/0/3, SW_BUCK 4/0/3, BST_BUCK 2/0/2 (tracks/vias/pads): removed 0, added 0 for all. Also unchanged: VBAT, VBAT_RAW, +5V. |
| Nothing else changed vs round 5 | **Confirmed.** Net-level diff round 5 -> HEAD: only LINE_L, LINE_R, SCL, SDA, START and the one U6_7 via; 0 pad changes. |
| No isolated copper, no slivers | **Confirmed by DRC** (warnings enabled, none reported). |
| No new acute angles | **Mostly confirmed.** I found 9 new junction angles below 89.5 deg vs round 5 (5.3, 18.4, 36.0, 45.6, 47.4, 78.7, and three at 0 or 86.4 deg). Every one lies inside a pad or via copper (zero-length-ish escape stubs from a pad centre, e.g. SDA at DP0.4 (140.7, 90.6), SCL at DP0.3, START at KEY3.1 and at the via (138.0, 113.7)). No acute angle exists in bare track copper. Non-blocking, cosmetic only. Round 5 had 45 such junctions, HEAD 39. |
| No signal track across the plane split edge | **Mostly confirmed.** F.Cu tracks of all five nets lie over In1 GND (no BAT_SYS under them). On B.Cu, short pieces overlap the In2 BAT_SYS edge: SCL 1.5 mm, SDA 2.0 mm, LINE_R 0.5 mm, START 1.9 mm in total, in segments of 0.1 to 1.2 mm near pads and vias; one SDA segment (143.6,90.0)-(147.68,90.0) straddles the edge by 0.18 mm. No track runs long distance along or across the GND/BAT_SYS gap. Accepted: BAT_SYS is decoupled by the bulk caps, so the return path is not broken; these are 0.5 to 2 mm of signal over a power plane edge. |

START was ripped and re-laid (103.7 -> 143.2 mm, 6 -> 9 vias); it is routed (0 unconnected). Pre-existing note: SDA now has 9 vias and START 9; more layer changes than before on slow I2C and a key line, acceptable.

## 3. Fab package [M]

- **sha256:** all 81 entries in `fab/README.md` (zips, assembly CSVs, DRC JSON, Gerbers, drills, job files, board and panel files) match the files on disk. 0 mismatches, 0 missing. The members of all three zips are byte-identical to the unzipped folders. Source boards and panel hashes equal the README (`27d69c87...`, `e269009f...`, `158be9c7...`).
- **Layer names:** panel set has `F_Cu.gtl`, `Inner1.g1`, `Inner2.g2`, `B_Cu.gbl`, F/B Mask, F/B Silkscreen, F/B Paste, `Edge_Cuts.gm1`; job file lists them as Copper L1 Top, L2 Inr, L3 Inr, L4 Bot, 4 layers, 1.6 mm, finish HASL lead-free. Per-board sets carry the same layers with the board's own names. Mask, silk and paste layers all contain objects (F mask 1768, B mask 1897, F/B silk and paste non-empty).
- **Drills (own Excellon parse):** PTH 555 holes: 0.30 x291, 0.40 x118, 0.80 x16, 0.889 x50, 0.914 x54, 0.95 x8, 1.016 x6, **1.30 x8**, 2.5 x4. NPTH 40 holes: **0.5 x28 bites** (four groups of 7 at 1.0 mm pitch, y = 43.05 and 45.05, x = 23.67..29.67 and 50.35..56.35), **2.0 x4 tooling** at (2.5, 2.5), (2.5, 85.604), (77.522, 2.5), (77.522, 85.604), **3.0 x8 mounting**. The 1.3 mm holes are at the wire pad positions (X 40.44/45.44/54.34/59.34 at Y 9.75; X 41.49/46.49/53.59/58.59 at Y 49.80). Matches README.
- **Outline:** the Gerber Edge.Cuts (276 objects) reproduces the panel `Edge.Cuts` of `panel/MiniSumo_panel.kicad_pcb` after the origin shift (0, 83.104) and Y flip: symmetric difference 0.003 mm2 of 49.2 mm2 line area. Bounds -0.05..80.072 x -0.05..88.154 (line width 0.1).
- **Copper vs boards:** per-board F.Cu and B.Cu Gerbers were rasterised to polygons and compared with the refilled copper of the board (tracks, pads, vias, fills, teardrops): symmetric difference 6.2 / 3.6 mm2 (DRV8874 F/B, copper 1873 / 779 mm2) and 8.1 / 5.4 mm2 (TA6586 F/B, 1788 / 1990 mm2), under 0.5 %.
- **DRV8874 F.Cu top GND pour:** present independently. Gerber regions: largest 817 mm2, then 89, 66, 55, 47, 45 mm2 (18 regions >= 2.2 mm2, 143 in total, area 1394); the pcbnew refill of the board gives the same top regions (GND 817, 89, 66; M_L_2 55; M_R_2 47). Motor zones are all present (non-teardrop zone polygons: 25/25 F.Cu and 4/4 B.Cu on DRV8874, 41/41 and 29/29 on TA6586 covered by Gerber copper). TA6586 B.Cu 709 and 342 mm2 GND regions present.
- **Teardrops:** board files hold 88 F + 79 B (DRV8874) and 88 F + 75 B (TA6586) teardrop zones [M]. In the Gerbers, 74/88, 77/79 (DRV8874) and 75/88, 69/75 (TA6586) are at least 98 % covered by Gerber copper; all are at least 77 % covered. The shortfalls are edge clipping differences of the kicad-cli refill against my pcbnew refill (total uncovered area < 3 mm2 per layer), not missing teardrops. Gerbers contain more teardrop-size regions (143 vs 113 on DRV8874 F.Cu) than my pcbnew refill, consistent with the README "refill added regions" statement [C].
- Panel region counts equal the per-board sums (F.Cu 296 = 153+143, B.Cu 251 = 128+123) [M]; areas 2671 = 1277+1394.
- Not done [U]: no fabricator CAM/viewer, no GerbView. The PNG renders in `fab/reports/` are of the old export.

## 4. BOM / CPL [M]

Independent classification from the panel footprints (pcbnew attributes): 134 non-skipped footprints; SMD and not DNP 106; hand 22; DNP 6.

- **Designator sets:** JLCPCB, PCBWay and Elecrow BOMs have the same 104 designators; the three CPLs have the same 104 rows, no duplicates; BOM set equals CPL set [M].
- **vs independent SMD set:** difference is exactly U106 and U107 (DRV8874PWPR, deliberately moved to the hand list, owner decision). Hand list: 24 rows = independent 22 + U106/U107; it contains M1, M2, M101, M102, U106, U107 and the modules (U13/U113, U15/U115, DP0/DP100, TSOP/TSOP_2, headers, XT30U x2).
- **DNP** C14, C114, R9, R10, R109, R110: absent from every BOM and CPL; listed in `panel_DNP.csv` (6 rows); `panel_BOM_full.csv` = 134 rows (104 SMD, 24 HAND, 6 DNP).
- **C11, C13, C111, C113:** Top, rotation 90 raw, 270 in the JLCPCB CPL; board attribute side F.
- **Sides:** 51 top, 53 bottom.
- **LCSC:** every one of the 28 BOM lines has an LCSC code. For all 104 refs the code equals the board `LCSC` field or `lcsc_picks.csv`, with C32/C132 overridden to C5449000; footprint in the BOM equals the board footprint for all 104; picks value and footprint agree with the board (only text difference `0R` vs `0`). No conflict between a board LCSC field and a pick. Plausibility by value/footprint (my knowledge, no live lookup): C49678 100nF 0805, C14663 100nF 0603, C28323 1uF 0805, C17414 10k 0805, C25804 10k 0603, C25803 100k, C22775 100R, C4190 2.2k, C22790 12k, C21189 0R, C22859 10R, C81464 MMBT3904LT1G, C12891 22uF 1206 are consistent. Not independently checkable: C3445246 (470 uF can), C5449000, C7394021 (clone), C728306 (2 mR 2512), C49234124 (key), C54620127 (4.7 uH APV), C2071056, C2864837, C188412, C107147 [U]. `lcsc_picks.csv` status says "land pattern vs datasheet not compared" for two picks; stock figures date from the picks files, not from today [U].
- **JLCPCB rotations:** recomputed from the `make_assembly.py` offset table (SOT-23, TSOT-23 +180; TSSOP, HTSSOP, VSSOP-10 +270; CP_Elec +180; bottom formula 180 - rot) on a fresh `kicad-cli pcb export pos --use-drill-file-origin` of the panel with aux origin (0, 83.104): **0 rotation mismatches, 0 position mismatches, 0 side mismatches** against the shipped CPL (104 rows). PCBWay and Elecrow CPLs equal the raw export exactly (hash 5dc6706c... identical to the raw file). That the table is right for the real fabricator, and that PCBWay/Elecrow accept raw values, is [U]; D_SMB, L_APV_PNR4020 and Hanxia key have no published rule and stay raw.
- Hand list positions in README (R105 76.34/26.75, M101 54.34/9.75, TSOP_2 15.39/9.05) agree with the panel (gerber frame y = 83.104 - kicad y) [M]. Hidden-reference counts 56 (TA6586) and 62 (DRV8874) agree [M].

## 5. Fabrication rules on the final panel [M]

Rules from `docs/fabrication-rules.md`. The panel `.kicad_pro` is looser than the board rules (via 0.55, hole-to-hole 0.35, text 0.8, silk clearance 0). I reran DRC on a scratch copy with the stricter set: min track/clearance 0.15, via diameter 0.7, annular 0.2, hole-to-hole 0.45, hole clearance 0.25, copper to edge 0.7, text 1.0 / 0.15, silk clearance 0.15, with silk, text, sliver, isolated copper, dangling track/via at error severity. **Result: 0 errors, 0 unconnected, only the 44 library warnings.**

| Rule | Result |
| --- | --- |
| Track/space >= 0.15, via 0.7/0.3, annular >= 0.2 | Pass (strict DRC). Drills: smallest 0.30 mm. |
| Hole to hole >= 0.45 | Pass (strict DRC). Mouse-bite pitch 1.0 mm with 0.5 mm holes gives 0.5 mm wall [C]. |
| Copper to edge >= 0.7 | Pass (strict DRC). |
| Mask web >= 0.25 (Elecrow) | Pass from the mask Gerbers: smallest web between separate openings 0.26 mm (F, U106/U107 area) and 0.29 mm (B); 0 webs below 0.25 [M]. The 0.24 mm narrowed openings remain a fabricator question [U]. |
| Silk text >= 1.0 mm height, >= 0.15 mm stroke | Pass: 174 visible silk texts, all height 1.0 mm or more (162 at 1.0/0.15, 6 at 1.0/0.16, 4 at 1.5/0.15, 2 at 1.22/0.2); none thinner than 0.15. |
| Silk line >= 0.15 | Pass for footprint and text strokes (min 0.15). Fails only for the logo polygons (A5), which are 0-width filled shapes with 0.014 to 0.25 mm features. |
| Silk inside the board outline | Pass: all 174 visible silk text bounding boxes lie fully inside their board outline (strict containment, no tolerance; board outlines rebuilt from Edge.Cuts, 3007 mm2 each). |
| Silk over pads | Pass in DRC (silk clearance 0.15 as error); Gerber silk is clipped off exposed copper by `--subtract-soldermask`. |

Other [C]: the written stackup in the work copy sums to 1.580 mm (0.035+0.4917+0.0175+0.4917+0.0175+0.4917+0.035) against the declared 1.6 mm board thickness; the order form value governs. The job file Revision reads `rev?`. Neither matters for the fabricator but is untidy.

## 6. Stale or contradictory text

`fab/README.md`:

1. "teardrops on both boards (156 on TA6586, 167 on DRV8874)" in the first section; the fill-proof section and the board files give 88+75 = **163** on TA6586 after round 6 (156 is the round 5 count). Contradiction.
2. "`docs/review/rev21-fabrication-cost.md` says 90.02 x 88.10: stale or wrong". The file now says 80.02 x 88.10 (line 7, same text also says finish "not yet made", which contradicts the HASL decision). The README note is itself stale; MORNING_CHECKLIST E5 says the doc was updated. Fix the finish text in that doc.
3. Header "boards at commit 00de36a" while HEAD is 26425c1 (the export commit; no board change between, OK) and "DRAFT, no independent review": this report is that review. Update the status line after the owner has read it.
4. "ERC was not rerun in this export": now rerun, 0 errors / 0 warnings (this report).
5. Open item 6 says round 6 "not re-reviewed [U]": it is re-reviewed here; R-A is closed (min gap 1.0 mm vs 0.21 mm). Remaining part of item 6, C14 DNP ripple, stays.
6. Panel warning list: "2 lib_footprint_mismatch (R4, R104, R_2512)" names three items for two warnings.
7. `docs/fabrication-rules.md` (referenced as authority) says "mouse bites 0.6 mm holes at 0.4 mm spacing" and "Finish ... not yet chosen". The panel has 0.5 mm holes at 1.0 mm pitch and the finish is HASL lead-free.
8. README says the rules section "Smallest drill 0.30 mm ... not re-measured": measured here (0.30 mm).
9. README table of the three PNG renders is flagged stale; the files are still in `fab/reports/` and in the hash list (risk of someone using them). Consider removing or regenerating.
10. README/CHECKLIST mention `fab/.work/` intermediates; `.work/` is not in the delivered package but its hashes are listed. The hash of `fab/.work/panel6/...` cannot be verified by a third party.
11. The shipped Gerbers do not contain copper weight or finish except in the job file (README states this correctly).

`fab/MORNING_CHECKLIST.md`:

1. C1 (XT30U footprint vs fabricated connector) and C2 (height of cans / KEY / JP) are still open items, but Decision 7 in the same file says the XT30U footprint question and display-over-L1/U18 height are closed by the owner. Contradiction; strike C1 and the closed part of C2.
2. D2 (OUT2 necks, "may or may not have been changed in round 4") is stale: round 5 widened them; replace with the actual neck geometry.
3. D3 (SDA runs 19.5 mm beside U7_7 with 0.20 mm gap) is **fixed by round 6** (SDA min gap 1.80 mm). Stale; the scope check can be kept as a generic bench check.
4. E7 "Independent review of the export itself does not exist" is now false.
5. The header "Sources" list omits `2026-12-21-round6-ta6586.md` and this report; it still calls round 5 reports the latest.
6. Section B item 5 asks about via filling "under each DRV8874" for factory assembly; U106/U107 are hand soldered now, so the question concerns the owner's own soldering and the board's TA6586 U6/U7 DIP pad 17 vias differently worded in README (8 vias each); reword once to avoid two different counts (README: 8 vias per driver, B5: 16 per board; both consistent, only the context changed).
7. Decision 6 says "all 62 SMD gaps filled" and Decision 8 says "Assembly set is now 106 SMD parts" before correcting to 104; the 106 line is a leftover that reads as a contradiction.
8. E4 and E1 refer to "14 hand parts with no LCSC", but `panel_BOM_full.csv` has LCSC numbers for some hand parts (TSOP_2 C44620, U106 C1855818); harmless but the list `panel_missing_LCSC.csv` is the source of truth.
9. Decision 3/D header "Current gate" counts are right (0/0/0) and match my run.
10. Panel `.kicad_pro` rules (looser than board rules) are noted in E5; still not fixed. My strict rerun is clean, so it is a hygiene item.

## What I did not check

- Circuit function, symbol pinouts and footprint-to-datasheet fit (earlier reports; imported footprints never compared with datasheets) [U].
- Live LCSC/JLCPCB stock and land patterns of picked parts [U].
- Fabricator acceptance of: 0.5 mm NPTH bites, 0.24 mm narrowed mask, SMD-only assembly, via-in-pad, two designs per panel, white mask with black silk [U].
- Placement previews at the fabricators (bottom-side rotations are the usual error source) [U].
- Thermal and current capability of the narrow motor necks; bench checks [U].
