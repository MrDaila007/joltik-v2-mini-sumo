# Rev 2.1 final verification (git HEAD beed4a4)

21 December 2026. Independent read-only re-review by the Verification role. No board, schematic, panel or fab file was edited (git status shows only untracked `panel/`, `boards/DRV8874/.history/` and my scratch dir). Raw outputs and scripts: `PCB/reports/review/raw-2026-12-21-final/` (ERC/DRC JSON, pcbnew scripts). Tools: KiCad 10.0.9 `kicad-cli` and `pcbnew` (Flatpak, via `source scripts/pcb-env.sh`).

Labels: [M] measured on the files, [C] calculated from measured numbers, [D] from a datasheet in `docs/datasheets/`, [L] read from the live LCSC product listing today (not a datasheet), [U] unverified.

## Verdicts

| Object | Verdict |
| --- | --- |
| DRV8874 board | PASS, one accepted risk (via-in-pad, fab answer missing) |
| TA6586 board | NOT READY: the "2S ONLY" silk is outside the board outline (finding F1) |
| Panel | PASS on all fab rules except F1 (same text) and cosmetic silk items |
| Export (Gerber, drill, BOM, CPL) | Files are consistent and hashes match; DO NOT ORDER yet: F2 (two LCSC parts out of stock), F3 (D101 and bottom-side polarity unverified on the fab preview) |

## Blocking findings

**F1. The "2S ONLY" silk on the TA6586 board lies outside the board outline, in the 2 mm panel gap. [M]**
- Text `2S ONLY` (B.SilkS, size 1.0 mm, bold) at board (118.0, 121.0). pcbnew bounding box: x 112.40 to 118.00, y 120.44 to 121.56 mm. The TA6586 bottom outline edge is the line y = 120.353 (board interior is y < 120.353; board spans y 82.30 to 120.353).
- So the text is 0.09 mm beyond the edge, entirely outside. In the panel the same text sits at panel y about 38.14 to 39.26, between the TA6586 edge (y 38.052) and the DRV8874 edge (y 40.052). Panel DRC with silk-to-edge 0.15 reports `silk_edge_clearance`, actual 0.0459 mm, item "PCB text '2S ONLY' on B.Silkscreen" at (11.94, 38.70). The board DRC does not flag it because the text does not cross the edge.
- Effect: the owner decision "mark TA6586 as 2S only" is not implemented on the physical board. The text is in the routed-out gap and will not exist on the delivered board [C]. Power review finding 3 (no clamp, 15 V absolute maximum [D: TA6586 datasheet, Vcc max 15 V]) therefore stays open until the text moves inside the outline (about 1.2 mm of free space is needed above y 119.65; check pads and the mouse-bite zone) and the panel and Gerbers are regenerated.
- Severity: blocking for closing power finding 3; harmless to fabrication itself.

**F2. Two BOM parts show 0 stock on LCSC today. [L]**
- C1855818 DRV8874PWPR (U106, U107): stock 0 (all warehouses, domestic and overseas 0).
- C89632 Samsung CL31B106KBHNNNE 10 uF 50 V 1206 (C32, C132): stock 0.
- JLCPCB's own warehouse stock was not checked [U]. Without stock the assembly order cannot ship these lines. The DRV8874 is the core part of that board. Re-check on the JLCPCB parts page right before ordering, or pick alternatives.

**F3. Polarity and rotation of the bottom-side polarised parts are not verified. [U]**
- 59 of 108 parts are on the bottom. The JLCPCB CPL formula is third-party (KiBot), and `assembly/CPL_rotation_audit.md` says D_SMB (D101) has conflicting sources and raw rotation is kept. A reversed D101 (SMBJ15A across BAT_SYS and GND) would short the pack through its forward diode [C: forward conduction at roughly 0.7 V]. Reversed electrolytics (6x) and ICs are the other risks.
- Board pad assignment is correct for the clamp direction: D1/D101 pad 1 (cathode in `D_SMB`) is on BAT_SYS and pad 2 on GND [M].
- Gate: this must be settled in the fabricator's placement preview before payment; it is not blocking the Gerber set. I rate it blocking for the assembly order only.

## Power review blocking findings (2026-12-21-power-emc.md)

**B1. INA237 Kelvin taps on the DRV8874 board: CLOSED. [M]**
- R4 (2 mohm, 2512) pads: pad 1 BAT_IN at x 173.537, pad 2 BAT_SYS at x 179.463, both y 103.725 to 107.075 (north end = element-facing side, towards U19 at y 101).
- BAT_IN tap: a 0.2 mm stub starts at (173.54, 104.0), 0.275 mm inside the pad's north edge, then runs (173.5, 103.3), (172.5, 102.3), (172.5, 99.7), F.Cu to (175.7, 99.5), via (175.9, 99.3), B.Cu to via (179.5, 101.7), to U19 pad 8 and, via (182.5, 98.0), to R5 pad 1. BAT_SYS tap: stub (179.46, 104.0), (179.46, 103.3), F.Cu only, to R6 pad 1 (183.225, 100.5).
- Sharing: connectivity (pcbnew, same-net track/via/pad graph) gives the BAT_IN tap as its own island {R5.1, U19.8} joined to R4.1 only through the stub; the BAT_SYS tap is its own island {R6.1} joined to R4.2 only through its stub. Minimum copper distance from the tap tracks to load copper on the same layer: 0.30 mm (BAT_IN) and 1.15 mm (BAT_SYS) [M, excluding the stub start inside the pad]. Previously the taps merged into the load track at (180.7, 105.8) and the 1.8 mm trunk at (174.2, 107.4); those junctions are gone. The only shared copper left is the R4 pad itself, which is the element terminal.
- Caveat [M]: the BAT_IN load trunk (2.6 mm track ending at (173.5, 105.0)) overlaps the pad area up to y 103.70, so the stub begins on the pad where trunk and pad overlap. This equals the TA6586 arrangement that the power review accepted (taps start at the north end of the pad). I calculated no residual error.
- INA_INP and INA_INN are separate islands that only reach the load nets through R5 and R6 (10 ohm) [M].

**C33 -> U18 VIN link: present on both boards. [M]** DRV8874: C33.1 (BAT_SYS), C32.1 and U18.2/U18.3 are in one track island (x 171.98 to 175.73, y 91.0 to 94.6) with no plane needed. TA6586: C33.1 and U18.3 are joined by track; U18.2 with C32.1 (same net; the two U18 pins are connected through the net, not by a direct track).

**Extra vias: present on DRV8874. [M]** Diff of 2a2e2d2^ against HEAD: 148 to 156 vias, 8 added, none removed: GND x6 at (154.9, 90.1), (168.6, 89.4), (169.4, 90.1), (169.4, 111.0), (182.2, 96.4), (182.3, 88.4); BAT_SYS (154.3, 106.5); BAT_IN (175.9, 99.3), the last being the Kelvin-tap via. TA6586: 147 vias, no change (its round-4 delta was 16 lines of tracks).

**B2. Via-in-pad under the DRV8874 exposed pad: OPEN, accepted risk. [M]** U6 and U7 pad 17 (GND) each hold 8 vias (drill 0.3 mm, 16 total); `docs/fabrication-rules.md` says "via in pad not allowed unless plugged". `fab/fab-inquiry.md` question 4 is still an unsent draft [M]. Function is not at risk for a prototype; the risk is solder wicking [U]. Order only with the fab's written answer or with this accepted.

**B3. No clamp on TA6586: OPEN until F1 is fixed.** D1/D101 SMBJ15A (LCSC listing: 15 V standoff, 24.4 V clamping [L]) is populated on the DRV8874 board only; a clamp above 15 V would not protect the TA6586 anyway (owner chose "2S only"). Full 3S is 13.05 V (project figure, not remeasured). On DRV8874: DRV8874 VM absolute maximum 40 V [D], AP63205 VIN 35 V DC [D], so a 24.4 V clamp is within device ratings; it is within 0.6 V of the 25 V ratings of the 470 uF and 22 uF capacitors [C], a short-pulse stress that I accept as is. The SMBJ15A datasheet is not in `docs/datasheets/` [U].

## 1. ERC and DRC (rerun, in place, files unchanged afterwards)

Commands: `kicad-cli sch erc --severity-all`; `kicad-cli pcb drc --format json --severity-all --schematic-parity --all-track-errors --refill-zones` (panel without parity: it has no schematic). Git status after the runs: no tracked file modified.

| | ERC | DRC errors | Unconnected | Parity | Warnings |
| --- | --- | --- | --- | --- | --- |
| DRV8874 | 0 | 0 | 0 | 0 | 9 `lib_footprint_mismatch` |
| TA6586 | 0 | 0 | 0 | 0 | 9 `lib_footprint_mismatch` |
| Panel | n/a | 0 | 0 | n/a | 55: 38 `lib_footprint_issues`, 2 `lib_footprint_mismatch`, 11 `silk_over_copper`, 3 `silk_overlap`, 1 `silk_edge_clearance` |

This equals the README gate table [M]. The warnings are the same as in the earlier report (imported footprints, no library table in the panel, silk of three-digit refs). A clean DRC does not detect F1, because the text does not touch the edge.

## 4. Panel rules on the final panel file

The panel project is looser than the project rule table: `min_text_height` 0.8 (rule 1.0), `min_hole_to_hole` 0.35 (rule 0.45), `min_via_diameter` 0.55 (rule 0.7), `min_silk_clearance` 0 (rule 0.15). I therefore re-ran DRC on a scratch copy with the strict values (text 1.0/0.15, hole-to-hole 0.45, via 0.7, annular 0.2, copper to edge 0.7, track and clearance 0.15, hole clearance 0.25, silk 0.15; the copy was moved to Trash afterwards). Result in `drc_panel_strict.json`:

| Rule (docs/fabrication-rules.md) | Result |
| --- | --- |
| Track width and spacing 0.15 | 0 violations [M] |
| Via 0.7/0.3 and annular ring 0.2 | 0 violations [M] |
| Hole to hole 0.45 (bites: 0.5 mm holes at 1.0 mm pitch, 0.5 mm web) | 0 violations [M] |
| Copper to edge 0.7 (README open item 3 on U13 at 0.6585 mm is not reproduced: no violation at 0.7) | 0 violations [M] |
| Silk text 1.0 mm, 0.15 mm stroke | 0 text height or thickness violations [M] |
| Mask web at least 0.25 | smallest 0.26 mm (U19 pin to pin, U6/U7 pin 1-2), next 0.29 mm (U17); my script on both boards, different-net pads, mask margin from pad data [C]. KiCad has no web check; vias not included |
| Silk 1.0 mm / pad clearance 0.15 | 34 strict silk errors: 14 `silk_edge_clearance`, 9 `silk_overlap`, 11 `silk_over_copper` [M]. All are cosmetic except the "2S ONLY" one (F1). Others: R105 ref at the edge, RP2040-Zero U15/U115 outline touching the edge, `NC/ST/G/3V3/R/+5` header labels clipped by the bite pads, U124/R103/R110/TP refs. Fab trims silk over exposed copper [U] |

Edge coordinates and the Gerber outline: panel file Edge.Cuts bbox x 0 to 80.0221, y -5 to 83.104 (88.104 tall); Gerber `Edge_Cuts.gm1` bbox x 0 to 80.0221, y 0 to 88.104 [M, y flipped about the 83.104 origin, as the README states]. Match.

## 3. Fab export

- **Hashes: all 31 sha256 entries in `fab/README.md` match the files [M]**, including the three kicad_pcb files, the zips, the BOM/CPL CSVs and `make_assembly.py`. The three zips are byte-identical to the unzipped folders [M]. HEAD tracked files have no uncommitted diff.
- **Panel zip: 15 files [M]**: F_Cu, Inner1.g1, Inner2.g2, B_Cu, F/B Mask, F/B Paste, F/B Silkscreen, Edge_Cuts, PTH.drl, NPTH.drl, drill_report, job. X2 functions Copper,L1/L2/L3/L4. The job file lists all 11 layers and every path exists. Per-board zips use different names (BoardOutLine, TopSilkLayer) but also carry Inner1/Inner2.
- **Drill [M]**: NPTH 28 holes 0.5 mm (rows at Gerber y 43.05 and 45.05, two 7-hole groups at each of two tabs), 4 x 2.0 mm tooling, 8 x 3.0 mm mounting; PTH 449 holes, smallest 0.30 mm. The drill report shows two separate 0.914 mm tools (8 and 46 holes), a harmless split.
- **Reproducibility [M]**: the Gerbers come from a work copy (`fab/.work/panel4`, git-ignored) with the stackup added and the origin moved. The committed `panel/MiniSumo_panel.kicad_pcb` has no stackup, and `panel/` itself is untracked in git. Segment, via and footprint counts agree with the boards (2098 = 1045 + 1053 tracks, 311 = 155 + 156 vias), and the panel postdates the board files (panel 11:05:03, TA6586 11:04:38, DRV8874 09:52). The job file dielectric stackup is KiCad's default (3 x 0.4917 mm), not the fab's; say 4 layers, 1.6 mm, 1 oz / 0.5 oz in the order form.
- **BOM versus CPL [M]**: the board has 112 SMD footprints without DNP/exclude flags. 108 are in BOM and CPL; the same 108 designators are in both (no row in one without the other). The 4 left out are solder jumpers JP1, JP2, JP101, JP102, which are hand-set and documented. DNP on the board = R9, R10, R109, R110, identical to `panel_DNP.csv`, and none of them is in BOM or CPL. D101 is not DNP and is in BOM (C188412) and CPL (bottom). Footprint names in the BOM match the board for every reference. Raw CPL X, Y and side match the board (offset y' = 83.104 - y) for all 108.
- **LCSC versus value and package [L]** (listing model, package): all 30 BOM lines match value and package, for example C49678 YAGEO 100 nF 0805, C14663 YAGEO 100 nF 0603, C12891 Samsung 22 uF 25 V X5R 1206, C107147 22 nF 0805, C728306 Yageo 2 mohm 2512, C3445246 KNSCHA 470 uF 25 V D10 x L10.5, C7394021 UMW SN74LVC1G17 SOT-23-5, C2071056 AP63205WU-7, C2864837 INA237AIDGSR, C54620127 PNR4020-4R7M (31630 in stock), C49234124 Hanxia switch. No mismatch. Problems: F2 stock, and the Extended parts (22 nF, MMBT3904, SN74LVC1G17 clone, 470 uF, others) carry fees. Board and schematic LCSC fields are empty for the picked parts (they exist only in `lcsc_picks.csv` and the BOM), so a BOM regenerated from the schematic would lose them (low). Two rows for the 470 uF pick in `lcsc_picks.csv` show different stock (15390 and 53600); today's listing shows 53600. PCBWay BOM keeps MPN EEE-FK1E471P (C14/C114) and TI SN74LVC1G17DBVR while the LCSC code is the other part (README notes this).
- **CPL offsets [M]**: I recomputed the JLCPCB file from the raw CPL with the table in `make_assembly.py` (SOT-23 and TSOT-23 +180, TSSOP and HTSSOP and VSSOP-10 +270, CP_Elec +180; bottom `180 - rot + offset`): 0 differences in rotation, X, Y or layer over 108 rows. Family counts in `CPL_rotation_audit.md` (SOT-23-5 1 top / 11 bottom, TSOT-23-6 2/0, TSSOP-14 0/1, VSSOP-10 2/0, HTSSOP-16 2/0, CP_Elec 0/6, keys 4/0, L 2/0, 49 top and 59 bottom) agree with the data. PCBWay and Elecrow CPLs are byte-identical to the raw CPL. The offset rules themselves come from KiBot, not from JLCPCB, and were not tested on a real order [U].
- Minor doc drift: `docs/fabrication-rules.md` says "0.6 mm holes at 0.4 mm spacing" while the files have 0.5 mm holes at 1.0 mm pitch; the README is right.

## Accepted risks (non-blocking)

1. Via-in-pad under U6/U7 (B2), pending fab answer.
2. Mouse-bite acceptance (0.5 mm NPTH), mask 0.24 mm openings with white mask, SMD-only assembly and the Elecrow BOM template are all unanswered; `fab/fab-inquiry.md` is unsent [U].
3. Placement preview for 59 bottom parts and CPL offsets are third-party (F3).
4. Footprint land patterns of the KNSCHA 470 uF and others were not compared with datasheets (owner pick).
5. Gerbers were checked with parsers and DRC, not with a fabricator CAM viewer.
6. SN74LVC1G17 is a UMW clone, 22 nF and MMBT3904 are Extended parts.

## Needed before ordering

1. Move "2S ONLY" inside the TA6586 outline, regenerate the panel and Gerbers, rerun this review's F1 check (F1).
2. Replace or confirm stock for C1855818 and C89632 at JLCPCB (F2).
3. Confirm polarity in the placement preview, especially D101, the six electrolytics and the bottom ICs (F3).
4. Commit `panel/` (and the stackup/origin step) so that the Gerbers can be rebuilt from tracked files.

I did not check: SPICE or thermal figures, firmware, the TA6586 board's own Kelvin geometry beyond the earlier review, datasheet land patterns, and the fabricators' live rules.
