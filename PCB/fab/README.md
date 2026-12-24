# Joltik V2 Rev 2.2 fabrication outputs (DRAFT export, not a production release)

Re-exported 2026-12-24 from branch `rev2.2` with the round-1 non-firmware fixes (on top of 5c7d07d, not yet committed at export time): XT30 +/- silk, no top paste on the hand-soldered parts, documentation. Re-exported again the same day after a silkscreen cleanup (Joltik logo out from under SW1, reference labels next to their own parts): on both split boards only the two silkscreen layers differ from the cart upload, BOM/CPL and drill are identical. Nothing was ordered. Gerbers carry revision 2.2.

**Status: DRAFT.** The a6f86f4 fixes were re-verified (`../reports/review/2026-12-24-opus-reverify.md`); the round-1 fixes and these files have no independent review. No fabricator viewer or CAM check, no placement preview. Change record: `../reports/review/2026-12-24-r1-fab-fixes.md` (previous: `...rev22-xt30fix-export.md`).

**GP9 fit rule (never both):** SERVO build (default firmware): fit R34, J_SERVO1, J_SERVO2, leave R16 open. CENTRE SENSOR build: fit R16, leave R34, J_SERVO1, J_SERVO2 open, and build the firmware with `#define GP9_CENTRE_SENSOR` (Arduino) or `make GP9=sensor` (Zephyr).

## Order model

JLCPCB **Economic** PCBA, **top side only**; 4 layers, 1.6 mm, 1 oz outer / 0.5 oz inner, **green** mask, white silk, LeadFree HASL, Plugged vias. JLCPCB places every top SMD part except `Assembly=HAND` (C11, C13, DRV8874 U6/U7). Owner hand-solders all bottom parts (including Q2, R31-R33, C40, C41), those HAND parts, THT (including SW1), modules and wires. DNP: C14, R9, R10.

Panel: 80.02 x 98.10 mm, 4 mm gap between boards and to each rail, two 5 mm mouse-bite tabs per board edge. Fit SW1 after depanelling.

How to order: upload the Gerber zip; select green mask; enable PCB Assembly, Economic, Top Side, PCBA qty 2; upload the matching BOM and CPL; check every IC and switch in the placement preview. Panel: Panel by Customer, Different Design 2, tooling holes "Added by Customer" (whether Economic accepts a two-design panel is unconfirmed). Step-by-step read-only quote: `quote/BROWSER_TASK_3.md`.

**DRV8874 option:** R18/R19 are factory-placed 2.2k for DRV8874 (not in stock). If DRV8876 is fitted to U6/U7, rework R18/R19 to 1.2k (C22765).

## Counts

| | Panel | TA6586 | DRV8874 |
| --- | ---: | ---: | ---: |
| Placed by JLCPCB (top) | 59 | 29 | 30 |
| BOM lines | 18 | 16 | 16 |
| Basic part types | 11 | 9 | 10 |
| Extended part types | 7 | 7 | 6 |
| Hand-solder: bottom SMD | 55 | 27 | 28 |
| Hand-solder: top SMD (C11, C13, U6, U7) | 6 | 2 | 4 |
| Hand-solder: THT, modules, wire pads | 28 | 15 | 13 |
| DNP | 6 | 3 | 3 |

Extended: C54620127 (L1), C728306 (R4), C7394021 (74LVC1G17), C128416 (TS5A3167), C2071056 (buck), C2864837 (INA237), and on TA6586 C90755 (SN74LV4T125, stock was 926). Types from `../docs/design-decisions/rev22-bom-consolidation.md`.

## Gates (measured)

`kicad-cli pcb drc --severity-all --all-track-errors --refill-zones` (boards in place, with `--schematic-parity`; panel on the export work copy), reports in `reports/MiniSumo_*.drc.json`:

| Board | Errors | Unconnected | Parity | Warnings |
| --- | ---: | ---: | ---: | --- |
| panel | 0 | 0 | n/a | 69: 44 lib_footprint_issues, 6 lib_footprint_mismatch, 16 silk_over_copper, 3 silk_overlap |
| TA6586 | 0 | 0 | 0 | 17: 11 lib_footprint_mismatch, 5 silk_over_copper, 1 silk_overlap |
| DRV8874 | 0 | 0 | 0 | 18: 13 lib_footprint_mismatch, 5 silk_over_copper |

The extra mismatches (C11, C13; DRV8874 also U6, U7) are the intentionally removed F.Paste openings: do not run "update footprints from library" on them. `check_assembly.py` passes. ERC not rerun here (0 in the 2026-12-24 re-verification; schematics unchanged).

## Gerber check (parsed, not viewed in a fab viewer)

Outline: panel 80.02 x 98.10 mm, each board 80.02 x 38.05 mm; panel Edge.Cuts rendered and inspected. Regions F.Cu / Inner1 / Inner2 / B.Cu: panel 265 / 2 / 76 / 186, TA6586 162 / 1 / 34 / 124, DRV8874 103 / 1 / 42 / 62. Drill: panel 722 PTH + 60 NPTH, TA6586 349 + 4, DRV8874 373 + 4.

## Files

| Path | Content |
| --- | --- |
| `MiniSumo_Rev22_quote_package.zip` | Panel + both split sets + browser task |
| `MiniSumo_{panel,TA6586,DRV8874}_gerber_drill.zip`, `gerber_*/` | Gerber + drill, 15 files per zip (panel zip also in `quote/`) |
| `assembly/panel_*`, copies in `quote/` | Panel BOM/CPL (JLCPCB; PCBWay and Elecrow are raw and unverified), hand, DNP lists |
| `quote_split/<B>/` | Per-board sets |
| `selfbuild/assembly_*.pdf`, `selfbuild/checklist_*.md` | Hand-soldering drawings and checklists |

Regenerate (from `PCB/`, `pcb-env.sh` sourced): `tools/bin/kicad-python scripts/panelize.py`; `python3 fab/.work/prep.py <board> <workdir>` for `fab/.work/panel7`, `split_TA6586`, `split_DRV8874`; `bash fab/.work/export.sh`; then in `fab/`: `.work/pack.py`, `selfbuild/make_checklists.py`, `selfbuild/make_purchase_rev22.py`, `.work/pack2.py`; `selfbuild/make_assembly_drawings.py` from `PCB/`. 

## Open

1. Independent check of the XT30 fix and this export; DRV8874 XT30 body against the screw head (dry-fit) and R18/R19 value if DRV8876; JLCPCB placement preview (CPL rotations untested).
2. Live quote for the 98.10 mm panel; Economic acceptance of the two-design panel.
3. `selfbuild/purchase_LCSC.csv` and the order recipe are Rev 2.1. Rev 2.2 hand parts: `selfbuild/purchase_rev22.csv`; most prices unknown. SW1 KLS7-SS04-12F23-EG4 is bought locally.
4. SW1 footprint not checked on a real sample; see the power switch verification for the other hand-assembly cautions (S2-S5).
5. `reports/gerber_panel_*.png` are old renders, not of these files.
6. The Rev 2.1 panel (tag `rev2.1-order`) has the rail fusion bug.

## SHA-256

    8d675246a60018c33fa39c2d5cb8bd849d669c79e537e0aa2333a9d7d40b2702  MiniSumo_Rev22_quote_package.zip
    c395c10ea1f0857d0c3117ae2eb7bd9d0dde48f9a6354dc7b2499df569bb9d56  MiniSumo_panel_gerber_drill.zip
    c395c10ea1f0857d0c3117ae2eb7bd9d0dde48f9a6354dc7b2499df569bb9d56  quote/MiniSumo_panel_gerber_drill.zip
    28f58fa106ad622c67906470b6f6892875456cf0c7d92958b15d93fd4914db8c  MiniSumo_TA6586_gerber_drill.zip
    2b756f19f310f520a824210c7e23a1fba525cbbeb901c957df87868ea9e681b2  MiniSumo_DRV8874_gerber_drill.zip
    e35191e261cd524aea23abe0488e8aa8180cbcf54e3e1234f5bc5779d929dec3  quote_split/MiniSumo_TA6586_quote.zip
    5a2c808bb54f80e6dbf5daa463bc6faf749191c1651920fae28f4142b9d66075  quote_split/MiniSumo_DRV8874_quote.zip
    f2aa56c52a462f2f237e1996bccd0f240d8ce757b8b9d47ce1ac160c5fa18e51  assembly/panel_JLCPCB_BOM_SMD.csv
    987434c60ab79f155a9a038b949d469226f6b1d8cf00f027ea62591cc530094f  assembly/panel_JLCPCB_CPL_SMD.csv
    35082817ef08945eabfd2c51bc9be12abcc67a30be961bc343814347fc005302  assembly/panel_handsolder_THT.csv
    ac5a89196968d1a35ada773464841ea416478c6117fb72ea61b5ccaf6cbe9b71  quote_split/TA6586/assembly/TA6586_JLCPCB_BOM_SMD.csv
    7dcc30c1b391508903394437ed1ef167f245b6e473ab43dd8419bd8028976e16  quote_split/TA6586/assembly/TA6586_JLCPCB_CPL_SMD.csv
    bddae748da80537fae5577487c995122f97505842784b0eb9b62b7855bc3445e  quote_split/TA6586/assembly/TA6586_handsolder_THT.csv
    1819902ad19897abd0d864318b7ac880ec8b0cf75b733c8d4a1632fdd4141af1  selfbuild/assembly_TA6586_bottom.pdf
    91cd12bbdea3d7a2ed307f9502d4f93255cc3f1a1ce7956ea2b8797f3dec60b1  selfbuild/checklist_TA6586.md
    4e3a746d450f10ee8e8bb9af49b2dfb90fafb3d002ea0fb0dc0355603bfd7238  quote_split/DRV8874/assembly/DRV8874_JLCPCB_BOM_SMD.csv
    b8d73e33ae7d53e8d289dabc301fb8e061643d554adf7167631549d9ae7c6b71  quote_split/DRV8874/assembly/DRV8874_JLCPCB_CPL_SMD.csv
    dc055acf13e9c8603fe82a589a061d47e48f7ad6d7b2159cde91799fad42bcc7  quote_split/DRV8874/assembly/DRV8874_handsolder_THT.csv
    424971335fd168db7cdfeb1ef6fb9e70f5166f48741103271c21a51e7f0419ae  selfbuild/assembly_DRV8874_bottom.pdf
    e9955cc9e92d27f9d7307f34820a8dc8294db0ad21bb72c69ab1d8a6fb98dcd3  selfbuild/checklist_DRV8874.md
    b43c737b08ddb36ae00f4c003888fc16ef6c5d3e11bac768e197cb6baaf11fbb  selfbuild/purchase_rev22.csv
    9be107eea0d24f3faf00cbd1e83f462e6e450206eb72c1113a15e73d84c56bf1  ../panel/MiniSumo_panel.kicad_pcb
    3a33782c762b2a74f76d53520dd2a86bd497f67ee74a968e04e7493d8f7fe5a1  ../boards/TA6586/MiniSumo_TA6586.kicad_pcb
    bd55b5a53a692095596bacf156fcff2ded925e77ea51842029e3cfdb15ec8d1d  ../boards/DRV8874/MiniSumo_DRV8874.kicad_pcb


---

# Historic: Rev 2.1 notes

The files described below were overwritten by Rev 2.2 (tag `rev2.1-order` and `MiniSumo_Rev21_quote_package.zip` keep Rev 2.1). Do not use its hashes or counts for Rev 2.2.

# Joltik V2 Rev 2.1 fabrication outputs (DRAFT export, not a production release)

Generated 2026-12-21 (evening, after rounds 5 and 6) by the Manufacturing Engineer role from the git HEAD files: boards `boards/TA6586` and `boards/DRV8874` at commit 00de36a, and `panel/MiniSumo_panel.kicad_pcb` rebuilt by `scripts/panelize.py` at 21:56:46 (newer than both boards, which are 21:54:25 and 21:56:23). The panel file is **untracked in git** (`panel/` is `??`), so its hash below is the only record of what was exported. No `.kicad_pcb`/`.kicad_pro`/`.kicad_sch` was edited and nothing was ordered. Labels: **[M]** measured from files or tool output, **[U]** unverified, **[D]** owner decision.

**Status: DRAFT.** DRC gate passed [M] (below) but there is no independent review (Verification role) of these Gerbers; they were only parsed with gerbonara (numbers below), never opened in a fabricator viewer or CAM. Per `AGENTS.md` this is not a production release.

**TA6586 board: 2S only (silk text "2S ONLY" on the bottom).** No clamp on that board; 3S needs an active clamp (not designed).

Note: for C14/C114 (DNP, not in any BOM) and the ten SN74LVC1G17 the board MPN/Manufacturer columns still name the original parts (Panasonic EEE-FK1E471P, TI) while the LCSC code is the picked substitute (C3445246, UMW C7394021). JLCPCB matches on LCSC; PCBWay/Elecrow match on MPN, so review those two columns before sending the MPN-based BOMs.

## What changed since the previous export (11:05 files, commit deb0397 plus D101)

- Boards are now at round 5 and round 6 (commits through 00de36a): DRV8874 gets a top GND pour, motor-node zones and OUT2 necks widened; TA6586 motor zone clearance 1.0 mm and signal reroute; teardrops on both boards (156 on TA6586, 167 on DRV8874 [M, file text]).
- C11/C13 (and C111/C113) moved from the bottom to the **top** side under the OLED (CP_Elec_10x10.5, rotation 90 raw, 270 in the JLCPCB CPL). C14/C114 are **DNP** (owner decision) and excluded from BOM and CPL; they are listed in `panel_DNP.csv`. Bottom side has no tall part.
- M1/M2 (M101/M102) are no longer JST XH: they are `Wire_PTH_2x_P5.00mm_D1.3mm_Pad2.4mm` wire pads, hand-soldered (wire or BT2.0/XT30 on a short lead), not in factory BOM/CPL, no LCSC needed. 8 new 1.3 mm PTH holes in the panel; the old 8 x 1.0 mm JST holes are gone.
- U106/U107 (DRV8874PWPR) stay in the hand list (out of stock everywhere); C32/C132 stay LCSC C5449000.
- Silk warnings of the earlier DRC (11 silk_over_copper, 3 silk_overlap, 1 silk_edge_clearance) no longer appear in the panel DRC [M].
- Gerbers are exported with `kicad-cli --check-zones` (zones refilled before plotting); proof below.
- The Gerber job file now says outer `TrackToRegion`/`RegionToRegion` 0.2 mm (was 0.25): it is read from the current panel settings, not edited.
- Counts: SMD 104 parts in 28 BOM lines (was 106 in 30), hand 24 (modules, headers, 2 DIP-8 TA6586, 4 wire pads, U106/U107), DNP 6 (was 4), 134 parts total; top/bottom split 51/53.

## Gate results (measured, `kicad-cli pcb drc --severity-all --all-track-errors --refill-zones`, KiCad 10.0.9, run on the files above; boards also with `--schematic-parity`)

| Board | Errors | Unconnected | Parity | Warnings |
| --- | ---: | ---: | ---: | --- |
| panel (work copy, see Origin) | 0 | 0 | n/a (no schematic in the panel) | 44: 42 lib_footprint_issues (footprint libs not in the panel project), 2 lib_footprint_mismatch (R4, R104, R_2512) |
| TA6586 | 0 | 0 | 0 | 9 lib_footprint_mismatch |
| DRV8874 | 0 | 0 | 0 | 9 lib_footprint_mismatch |

Reports: `reports/*.drc.json` (rerun for this export). DRC with `--refill-zones` does not save the board; the boards in git were not modified. ERC was not rerun in this export (round 5 verification reports 0/0 for both schematics at 329ea02; the schematics are unchanged since, not re-checked [U]).

## Gerber fill proof (zones refilled by `--check-zones`) [M]

Parsed with gerbonara 1.5.0 (temp venv, outside the repo): count of `Region` objects and their summed area (mm2) per copper layer. "Stored" = the same command without `--check-zones` on the saved file; "Refilled" = the shipped export. "Old" = the previous export (11:05, round 4).

| File | Old regions | Stored regions / area | Refilled regions / area | Teardrop-size regions (<2.2 mm2) stored -> refilled |
| --- | ---: | --- | --- | --- |
| DRV8874 F.Cu | 0 | 113 / 1403 | 143 / 1394 | 95 -> 125 |
| DRV8874 B.Cu | n/a | 83 / 223 | 123 / 229 | 79 -> 119 |
| TA6586 F.Cu | 22 | 129 / 1287 | 153 / 1277 | 96 -> 120 |
| TA6586 B.Cu | n/a | 104 / 1530 | 128 / 1523 | 78 -> 102 |
| panel F.Cu | 22 | 242 / 2690 | 296 / 2671 | 191 -> 245 |
| panel B.Cu | n/a | 187 / 1754 | 251 / 1752 | 157 -> 221 |

- DRV8874 F.Cu: the top GND pour is present (largest region 817 mm2), plus the motor zones (next regions 89, 66, 55, 47, 45 mm2; 18 regions of 2.2 mm2 or more in total). The previous export had no regions at all on this board's F.Cu (it predates round 5). [M]
- Teardrops: the board files hold 88 F.Cu + 79 B.Cu teardrop zones on DRV8874 and 88 F.Cu + 75 B.Cu on TA6586 (file text, counted per zone layer). Refilled teardrop-size regions minus the non-teardrop small regions seen in the stored file give 88 / 79 (DRV8874) and 88 / 75 (TA6586): all present in the shipped Gerbers. The refill added 30 + 40 (DRV8874) and 24 + 24 (TA6586) teardrop regions that the stored files lacked. The split "teardrop vs other small region" is an inference from counts, not from region identity [C].
- Panel region counts equal the sum of the two boards (F.Cu 153 + 143 = 296, B.Cu 128 + 123 = 251) [M].
- Area is the sum of region polygons (overlaps not merged); use it for comparing runs, not as a copper area.

## Files

| Path | Content |
| --- | --- |
| `MiniSumo_panel_gerber_drill.zip` | Upload set for the panel: 11 Gerbers (RS-274X X2), job file, Excellon PTH + NPTH, drill report (15 files, flat) |
| `gerber_panel/` | Same files unzipped, plus drill map PDFs (not in the zip) |
| `MiniSumo_TA6586_gerber_drill.zip`, `gerber_TA6586/` | Per-board reference set (file names follow the board's own layer names, e.g. `BoardOutLine.gm1`) |
| `MiniSumo_DRV8874_gerber_drill.zip`, `gerber_DRV8874/` | Per-board reference set |
| `assembly/panel_{JLCPCB,PCBWay,Elecrow}_BOM_SMD.csv` | SMD-only BOM for factory assembly, 104 parts in 28 lines |
| `assembly/panel_{JLCPCB,PCBWay,Elecrow}_CPL_SMD.csv` | SMD-only position file, 104 rows (columns Designator, Mid X, Mid Y, Layer, Rotation); the JLCPCB file has the rotation table and bottom formula, the other two are raw |
| `assembly/panel_KiCad_raw_CPL_SMD.csv` | Raw kicad-cli values, reference only |
| `assembly/panel_handsolder_THT.csv` | 24 hand-solder parts (with Board and Note columns) |
| `assembly/panel_DNP.csv` | 6 DNP parts (C14, C114, R9, R10, R109, R110) |
| `assembly/panel_BOM_full.csv` | All 134 parts with class (SMD 104 / HAND 24 / DNP 6) |
| `assembly/panel_missing_LCSC.csv` | 14 hand parts without an LCSC code (all SMD parts have one; the 4 wire pads are not listed because they need none) |
| `assembly/CPL_rotation_audit.md` | Rotation rules, family counts, preview checklist |
| `reports/*.drc.json` | DRC gate output for this export |
| `reports/gerber_panel_*.png` | Renders of the **previous** export (11:05), **not regenerated**: stale, do not use as a check of these files |
| `make_assembly.py` | Builds `assembly/` from `.work/panel_fp.json` (footprint dump, `.work/dump.py` run with the KiCad flatpak python) and `.work/panel_pos_raw.csv` (`kicad-cli pcb export pos --use-drill-file-origin`) |
| `.work/` | Intermediates: panel work copy `panel6/`, per-run output `out_*`, stored-fill comparison `nofill_*`, `regen.sh`, `mkjob.py`, `fillproof.py`. Do not commit |

Layer files in the panel zip: `F_Cu.gtl`, `Inner1.g1`, `Inner2.g2`, `B_Cu.gbl`, `F/B_Paste` (.gtp/.gbp), `F/B_Silkscreen` (.gto/.gbo), `F/B_Mask` (.gts/.gbs), `Edge_Cuts.gm1`, `PTH.drl`, `NPTH.drl`. Inner layers were renamed from KiCad's `In1_Cu`/`In2_Cu` to `Inner1.g1`/`Inner2.g2` (Elecrow FAQ: "G1/Inner1 second layer, G2/Inner2 third layer"); the job file was written after the rename with the final names. Gerber X2 attributes still say Copper L2/L3. Silkscreen is clipped off exposed copper (`--subtract-soldermask`).

How it was exported (`.work/regen.sh`): `kicad-cli pcb export gerbers --check-zones --subtract-soldermask [--use-drill-file-origin] --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts`, then `export drill --excellon-separate-th --generate-map --generate-report`, then the job file from `pcbnew.GERBER_JOBFILE_WRITER` (kicad-cli does not write one). The flatpak kicad-cli cannot write to the host `/tmp`; outputs stay inside the repo.

## Origin and stackup (how the panel files differ from the source file)

The panel `.kicad_pcb` has **no stackup block** (copper weight) and its aux origin is (100, 90), outside the board. To avoid editing it, Gerbers, drill and CPL were produced from a **copy** (`.work/panel6/`) with (a) stackup written by `vendor/.../set_stackup.mjs`: 1.6 mm, 35 um outer / 17.5 um inner copper (1 oz / 0.5 oz), finish "HASL lead-free" (owner decision), (b) aux origin set to the lower-left of the outline (0, 83.104). The only differences between the copy and `panel/MiniSumo_panel.kicad_pcb` are the stackup block and that origin line (diff: 19 changed lines [M]). Measured: Gerber Edge.Cuts spans X 0..80.022, Y 0..88.104 mm (bbox -0.05..80.072 including the 0.1 mm line width); NPTH tooling holes at (2.5, 2.5), (2.5, 85.604), (77.522, 2.5), (77.522, 85.604), so Gerber, drill and CPL share one origin, Y up. Per-board sets use the board's own file with absolute origin and no stackup block (job file copper thickness not set): reference only.

Copper weight is recorded in the job file only. **Say "4 layer, 1 oz outer / 0.5 oz inner" in the order form**; also leave a comment that Inner1 = 2nd layer, Inner2 = 3rd layer.

## Order data (measured from files unless marked)

- Panel 80.02 x 88.10 mm (measured). `docs/review/rev21-fabrication-cost.md` says 90.02 x 88.10: stale or wrong; re-quote with 80.02.
- Holes in the panel (drill report): PTH 0.30 (291), 0.40 (118), 0.80 (16), 0.889 (50), 0.914 (54), 0.95 (8), 1.016 (6), **1.30 (8)**, 2.5 (4) = 555 plated; NPTH **0.5 (28 mouse bites)**, 2.0 (4 tooling), 3.0 (8 mounting) = 40 unplated [M].
- The 1.3 mm PTH are the motor wire pads: 4 per board (M1, M2: 2 pins each), 8 per panel; they sit at X 40.44/45.44 and 54.34/59.34, Y 9.75 (DRV8874) and X 41.49/46.49 and 53.59/58.59, Y 49.80 (TA6586) [M, `MiniSumo_panel-PTH.drl`].
- Finish: HASL lead-free (owner decision). Copper 1 oz outer / 0.5 oz inner (owner decision).
- Smallest drill 0.30 mm, via 0.7/0.3 per `docs/fabrication-rules.md` (project rules, not re-measured here).

## Assembly instructions

1. Scope: factory places SMD only (104 parts, both sides: 51 top, 53 bottom), owner hand-solders THT, the wire pads and U106/U107. Whether each fabricator accepts SMD-only assembly with THT left out is **unconfirmed** (see cost note). Ask before ordering.
2. JLCPCB: upload Gerber zip, enable assembly, both sides, upload `panel_JLCPCB_BOM_SMD.csv` (Comment, Designator, Footprint, "LCSC Part #") and `panel_JLCPCB_CPL_SMD.csv`. BOM and CPL designator sets are identical (104 each, no duplicates) [M]. All 104 SMD parts carry an LCSC code from the board field or `assembly/lcsc_picks.csv` (owner picks, e.g. UMW C7394021 for SN74LVC1G17, C3445246 for the 470 uF cans; C32/C132 -> C5449000 override); part checks are in `lcsc_picks.md`, datasheets were not compared.
3. PCBWay: `panel_PCBWay_BOM_SMD.csv` (Line#, Qty, Designator, MPN, Manufacturer, Description, Package, Type). Turnkey sourcing is by MPN; lines without MPN (generic R/C) need the value and package (Description/Package). Use `panel_PCBWay_CPL_SMD.csv`. Panel: "Different design in panel" (2 designs).
4. Elecrow: the Elecrow BOM template was **not seen**; `panel_Elecrow_BOM_SMD.csv` is a generic MPN/LCSC layout. Re-map when the template is available.
5. DNP (not in any BOM/CPL, not populated): C14, C114 (470 uF, owner decision, TA6586 has no current limit and the can does not fit under the display), R9, R10 (TA6586 I2C pull-ups) and R109, R110 (DRV8874 copies); the R pull-ups stay DNP until the OLED module pull-ups are measured. D101 (SMBJ15A clamp, DRV8874) is populated (bottom, C188412). The TA6586 board has no clamp (2S only).
6. Included in the SMD set: R5, R6 (10R, 0603, top), C38 (100nF 50V, 0603, top), C11/C13/C111/C113 (470 uF 25 V cans, now top, C3445246). DRV8874 refs are +100 (R105, R106, ...).
7. Not placed (no part): test points TP*, solder jumpers JP1/JP2/JP101/JP102 (set by hand), fiducials, mounting/tooling holes, KiKit bites.

## Hand-solder list (`panel_handsolder_THT.csv`, per panel, 24 rows)

`panelize.py` gives every panel reference a unique name: DRV8874 refs are +100 for letter+digit refs and carry a `_2` suffix otherwise (TSOP / TSOP_2, XT30U / XT30U_2, 3.3V_SEN / _2, 5V_SEN / _2, START_MODULE / _2). Rows: U6, U7 (TA6586 DIP-8, C128851), U13/U113 (HC-06), U15/U115 (RP2040-Zero), DP0/DP100 (OLED), TSOP/TSOP_2, headers, XT30U x2, **M1, M2, M101, M102 (wire pads: "wire pads, owner solders wire/connector")**, and **U106, U107 (DRV8874PWPR, hot-air, HTSSOP-16 exposed pad)**. The Board column is assigned by Y position. The `KiKit_MB_*` bite footprints (28), `KiKit_TO_*`, `Hole_*`, fiducials and TP*/JP* are excluded from every BOM and CPL (no KiKit row in any assembly file).

## Hidden references and hand-assembly positions (DRV8874 board and the pads you solder by hand)

Many reference texts are hidden on both boards (DRV8874: 62, TA6586: 56 footprints with a hidden Reference, counted from the board files [M]), so the silk shows no designator for them. For the hand assembly the five DRV8874 board references below are the ones that matter; the panel names are +100. Panel position is the Gerber/CPL frame (mm, origin lower-left of the outline, Y up; footprint origin; from the footprint dump) [M]. Board position is the absolute board-file frame.

| DRV8874 board ref | Panel ref | Part | Side | Panel position (X, Y) | Board position | State |
| --- | --- | --- | --- | --- | --- | --- |
| R3 | R103 | 10k 0603 | bottom | 6.74, 22.65 | 112.8, 102.7 | placed by factory |
| R5 | R105 | 10R 0603 | top | 76.34, 26.75 | 182.4, 98.6 | placed by factory |
| R6 | R106 | 10R 0603 | top | 76.34, 24.85 | 182.4, 100.5 | placed by factory |
| R9 | R109 | 4.7k 0603 | bottom | 5.14, 27.95 | 111.2, 97.4 | DNP (I2C pull-up) |
| R10 | R110 | 4.7k 0603 | bottom | 5.14, 25.85 | 111.2, 99.5 | DNP (I2C pull-up) |
| M1 | M101 | motor wire pads, 2 x 1.3 mm hole, 5.0 mm pitch | top | 54.34, 9.75 (holes X 54.34 and 59.34) | 160.4, 115.6 | hand |
| M2 | M102 | motor wire pads | top | 40.44, 9.75 (holes X 40.44 and 45.44) | 146.5, 115.6 | hand |
| TSOP | TSOP_2 | TSOP34838 (IR receiver) | top | 15.39, 9.05 | 121.45, 116.3 | hand |

TA6586 board for comparison: M1 / M2 at panel (53.59, 49.80) / (41.49, 49.80) (board 159.65 / 147.55, 115.6), TSOP at panel (15.39, 49.10) (board 121.45, 116.3). The TA6586 board is the upper half of the panel (Gerber Y above about 40), DRV8874 the lower half. Which wire pad is the left or the right motor was not checked here [U]. U106/U107 are in the panel at (43.2, 19.8) and (56.5, 19.8) (footprint origin, top) [M].

## Caveats on the CPL (unverified, no sample assembly done)

- Positions are kicad-cli values (mm, aux origin). The JLCPCB CPL has a rotation table and bottom-side formula applied (see `assembly/CPL_rotation_audit.md`; raw values in `panel_KiCad_raw_CPL_SMD.csv`); PCBWay/Elecrow CPLs stay raw. **Check every polarised part in the fabricator's placement preview**: U16-U24, U116-U124 (SOT-23-5), U17, U18/U118 (TSOT-23-6), U19/U119 (VSSOP-10), Q1, D101, L1/L101, KEY1/3/101/103, and the four top electrolytics C11, C13, C111, C113 (polarity, rotation 270 in the JLCPCB file). Full list: audit file.
- 53 of 104 parts are on the bottom side. Bottom rotation and X mirroring conventions are the most common source of 180-degree errors: confirm in the preview for each bottom IC.
- Coordinates are in the panel frame. Fiducial positions are in the Gerbers only (not in CPL).
- The 42 lib_footprint_issues warnings only mean the libraries `BackupProjects_...import-fps` and `MiniSumo_Motor` are not in the panel project's table.

## Parts without LCSC number

SMD: none. Hand-solder parts without one (14): 3.3V_SEN x2, 5V_SEN x2 (headers), DP0/DP100 (OLED), START_MODULE x2, U13/U113 (HC-06), U15/U115 (RP2040-Zero), XT30U x2 (XT30U-M). Listed in `assembly/panel_missing_LCSC.csv`; nothing guessed. Wire pads M1/M2/M101/M102 need none (owner solders wire or connector). The SN74LVC1G17 pick is a third-party clone (TI original out of stock) and the 22 nF 0805 is an Extended part.

## Open items

1. Independent review of the export is missing (Verification role); status stays DRAFT.
2. Mouse bites: 28 NPTH holes of 0.5 mm at 1.0 mm pitch (measured in `MiniSumo_panel-NPTH.drl`, two 7-hole groups on each side of two tabs). Whether the fabricators accept 0.5 mm NPTH bites on a 6 mm tab is **unverified**; ask. The boards are solidly joined to the top/bottom rails (no bites there): remove the rails by hand.
3. Gerbers were parsed with gerbonara and not opened in a fabricator viewer or GerbView; the PNG renders in `reports/` are from the previous export. Check the narrowed mask openings (0.24 mm, Elecrow bridge 0.25 mm unverified) and the U13 pad 1 distance to outline (0.6585 mm < 0.7 mm rule, from an old decision note, not re-measured).
4. SMD-only assembly acceptance, per-fabricator Elecrow BOM template, and prices are unconfirmed.
5. JLCPCB CPL rotation table comes from third-party rules and is unverified on a real order; D_SMB, L_APV_PNR4020 and the Hanxia key footprints have no published rule and stay raw.
6. Round 5 power/EMC review findings still open for the owner: TA6586 SDA/SCL/LINE_R close to motor copper (R-A, partly addressed by round 6 clearance 1.0 mm; not re-reviewed [U]), and C14 DNP (stall ripple on C11/C13 about 1.9x the FK rating on TA6586, accepted). See `reports/review/2026-12-21-round5-power-emc.md`.
7. Height of C11/C13 (10.5 mm can) against the 11 mm display stack (owner measured): +0.5 mm nominal, tape on the display underside; not measured with a real can [U].
8. Pad-17 via-in-pad on U6/U7 (DRV8874 driver pads, 8 vias each) and a 0.8/0.4 via inside the C13 GND pad on DRV8874: ask the fabricator about filling/plugging [U].

## Gerber check (measured: files parsed)

gerbv and a kicad-cli Gerber renderer are not installed. `gerber_panel/` was parsed with gerbonara 1.5.0: all 11 layers and both drill files read; Edge.Cuts bbox and the tooling holes match the stated origin; fill proof above. Not done: visual renders of this export, a mask-vs-copper overlay check, a fabricator CAM check.


## Hashes (sha256, regenerated with this export; README.md itself is not listed)

`fab/.work/panel6/...` is the work copy the Gerbers, drill and CPL were made from; `panel/...` is the source.

    df6c369ba3d3692f96ec65048694f9d9494406236d0b5a85ed13d806535ad45d  fab/MiniSumo_DRV8874_gerber_drill.zip
    9ef2855cf3a8f57d3566272aa3a6ef988a31bc53752c4b201c8b340bfab117cb  fab/MiniSumo_panel_gerber_drill.zip
    d4d46d7eb1ae9026b6b1d00a76a9e4bc5ee399f8c84360f515f425bd1845ff2a  fab/MiniSumo_TA6586_gerber_drill.zip
    f07db57fcf1d76dd10ddac71c8f19a150895e2b8a45ca3a30e40a4acee64a24a  fab/assembly/lcsc_picks.csv
    e3965a7af5081052a5c7937e45d039afdee23c6c78f4fe2e4b945d5ac24e3126  fab/assembly/panel_BOM_full.csv
    9158c4d3c69dec241e1ebeb4cbdd61a3b0c34e12c471ba8f8782d7ba4d90334f  fab/assembly/panel_DNP.csv
    063e01dacd431cdc2da0023a90997ccb191eed5fdf6e88fb13c4128bff7c696a  fab/assembly/panel_Elecrow_BOM_SMD.csv
    5dc6706c29f40bf7a495a873cd4e11ef91b7d7132afeac82ab5faae61f6477a0  fab/assembly/panel_Elecrow_CPL_SMD.csv
    0b6d8fea1fd71b143f833a5c7d43829ea91af3fc1c0feaed2bfa890e674e5d7e  fab/assembly/panel_JLCPCB_BOM_SMD.csv
    1b68a57cffe4d2eafc85c44b4df69ce1710c6f14d4a71db571f18e2b79eee27b  fab/assembly/panel_JLCPCB_CPL_SMD.csv
    5dc6706c29f40bf7a495a873cd4e11ef91b7d7132afeac82ab5faae61f6477a0  fab/assembly/panel_KiCad_raw_CPL_SMD.csv
    499fee6b7daa5ecfec5e3e0b33268cf686fc96f3e4521d56b011e8a7d86ee649  fab/assembly/panel_PCBWay_BOM_SMD.csv
    5dc6706c29f40bf7a495a873cd4e11ef91b7d7132afeac82ab5faae61f6477a0  fab/assembly/panel_PCBWay_CPL_SMD.csv
    acd43688e8ab3066ef80b2ce780ec98f63a13bd32e22a482af776bc5ad78ba79  fab/assembly/panel_handsolder_THT.csv
    9b92bdb35bdd826ffc5d83fd85c2c9d6834a6ffc2b095f2a9c2d38e50c3387c0  fab/assembly/panel_missing_LCSC.csv
    6752368a9bf012326a63d2fd1ff1cb33b6a4b9615506c82204fc9f724eb338da  fab/assembly/CPL_rotation_audit.md
    8efbd4488c3fd8b9311cf79e731a773c47bb4f028ee933a22e8d58dc59e2cf31  fab/reports/MiniSumo_DRV8874.drc.json
    890300fd721848a95cb6cdf0afb8ce10199ddc70ff911fd42f76ae97a25cb1e7  fab/reports/MiniSumo_TA6586.drc.json
    b851b62843857065b49a1caaf0ddfa919a279493fb1e75264ba2e388bb16349e  fab/reports/MiniSumo_panel.drc.json
    a8feaf5bf55a73d125a0cbcaba8d6c6ea3474ae844fd7163c1098641f9fd6dc3  fab/reports/gerber_panel_bottom.png
    58f8a8170331a27cefce29a7baf54beb9e0785586f1ada78e487d181b88fb874  fab/reports/gerber_panel_inner1.png
    3b76f4427df20fa5ba2c23facf0a56dcaa69d74062510327200d8b1d46201e16  fab/reports/gerber_panel_inner2.png
    d590d8b76c2b412b76e798d4f5757dffbed1d9fea8494763c4afbc21a80bddc0  fab/reports/gerber_panel_outline.png
    94cabe7533565f6b79e7074fe86f3250faf4c542fdd518d4235c60f4c6a11bc8  fab/reports/gerber_panel_top.png
    515e006e2829c443dba7d2941a62123acf8b588ddfc80008736d3ba039fcb76f  fab/make_assembly.py
    1d34ebd76cd7fe3666ae0f19de3a73f43bf63aa9700704980f1db7f2c9f014d9  fab/MORNING_CHECKLIST.md
    963faf0f756db5465decfe52fcb8eaba736cc960de50103528bfb7ddf13496ee  fab/gerber_panel/MiniSumo_panel-B_Cu.gbl
    523d62b9b39441c12ea972d1d216a3d254a7266000b9424a71ebf908104e998c  fab/gerber_panel/MiniSumo_panel-B_Mask.gbs
    18bc2c3a4cbf11e2ff3a2fa33e4294e558bee90a0c32fa8a1313da44359134ae  fab/gerber_panel/MiniSumo_panel-B_Paste.gbp
    abebc8aac876b5c988ff34a7a685046e177e742d5a8a30e8747e4e556d810c9a  fab/gerber_panel/MiniSumo_panel-B_Silkscreen.gbo
    86978ed55a2e50de9d300f23dfbd56e2d32be5f6137b6bfb77ce714c73901ceb  fab/gerber_panel/MiniSumo_panel-Edge_Cuts.gm1
    ee57159cabdc1fdbcfcf30f39a6e3ef912da34c81181406dbf6d197b649c700b  fab/gerber_panel/MiniSumo_panel-F_Cu.gtl
    13d839a705ebda8aa42655d9e8506825f520e1eaa68cc3d43067d1ef01216635  fab/gerber_panel/MiniSumo_panel-F_Mask.gts
    0c66b1bd3886795f6beb69fbcd2b0400d768074d098f90242ad7aa84e6eecbc7  fab/gerber_panel/MiniSumo_panel-F_Paste.gtp
    2dbc8137e505dfabe498fae670fb639318558f2f4d76c4f06fdcd3010779b2a7  fab/gerber_panel/MiniSumo_panel-F_Silkscreen.gto
    f4f74e19bcf3c08e75485a2f5de502c47ce330b47a85750c0e3642c44e80b7b4  fab/gerber_panel/MiniSumo_panel-Inner1.g1
    e8bbd2910daac2844149d6508a6b22e796377c69b8466d81bc09fcfb485902af  fab/gerber_panel/MiniSumo_panel-Inner2.g2
    8e5a2c668ecaa60cb27b1351aadd7a0df9e7e2f2db9c21f186cebaa2d7a05728  fab/gerber_panel/MiniSumo_panel-NPTH-drl_map.pdf
    ab0ab76e2539634877817e737adb9de0fb1dd3cbebdf2cb41e1d0e556c110020  fab/gerber_panel/MiniSumo_panel-NPTH.drl
    6ca221ff4a33300cae3d25861a2924b78ad4b5787bc9a9945e8ce3990ac5b827  fab/gerber_panel/MiniSumo_panel-PTH-drl_map.pdf
    3831698413f4564a272a374267176b677a7e469c10c2455a7c8fac2e828332ac  fab/gerber_panel/MiniSumo_panel-PTH.drl
    5fbf6b03e515e9ee6de566572777b8928fa1e227b5b1e3680e404ce5ccfcb40c  fab/gerber_panel/MiniSumo_panel-drill_report.txt
    0695f5c0a892f04a84f85e7b7d75507ede3fa1f898dbc97b0bb341a3d429280f  fab/gerber_panel/MiniSumo_panel-job.gbrjob
    0b9536ccc037deba6282da3d710fac2a5839f14270ae631dcb36e9141310c846  fab/gerber_TA6586/MiniSumo_TA6586-B_Cu.gbl
    891d9ea6227ac262a21ec1920f6f3561cbe99c4df8402b7b7d37cb849ac85043  fab/gerber_TA6586/MiniSumo_TA6586-BoardOutLine.gm1
    38de8636312a5b4ac622ff31d4b12d4ced3fd3bb86fb6172370d26fae160c3fe  fab/gerber_TA6586/MiniSumo_TA6586-BottomPasteMaskLayer.gbp
    5a64100925e547320dd7eda89916c07be404a4013ad7e89e67d92939b5baf394  fab/gerber_TA6586/MiniSumo_TA6586-BottomSilkLayer.gbo
    d8fdd5ac1344d50547d5cd76e5a0ece2ea6f914cac1cff52cb53215ebd99bd96  fab/gerber_TA6586/MiniSumo_TA6586-BottomSolderMaskLayer.gbs
    2259e4454fc79a824aa9f683daa5472e808736f05d2d4467071030d13834526c  fab/gerber_TA6586/MiniSumo_TA6586-F_Cu.gtl
    bc969de9a9dc793a56386278079fd6fbd50b7ed0f7983d0735b69b16a11010e3  fab/gerber_TA6586/MiniSumo_TA6586-Inner1.g1
    106f698714db82879afb965f653fd6ea07631499899ddf7f7978cacd54889d10  fab/gerber_TA6586/MiniSumo_TA6586-Inner2.g2
    acf7ce527b4e3f22cda207b2aaecbfa9d11e517568a0930fa9bd92b1e0129311  fab/gerber_TA6586/MiniSumo_TA6586-NPTH-drl_map.pdf
    51a0d54fe69fe6f02a2724ec4c6ce159a2d22a5eb4fa65c4fc7b74f7cfe472d4  fab/gerber_TA6586/MiniSumo_TA6586-NPTH.drl
    1e3e0db382dc93de967a6720cb5aa1c4a8d212ad49b86793d11cd851a647742e  fab/gerber_TA6586/MiniSumo_TA6586-PTH-drl_map.pdf
    66bcb05928395bb9a731a1275f0d49da787744e31224dcb42c8092c6eb8ea4b1  fab/gerber_TA6586/MiniSumo_TA6586-PTH.drl
    1c01d70130eb39022eafa9a8cdfc09434191d9574df018a8fd67c2c2f90b2e87  fab/gerber_TA6586/MiniSumo_TA6586-TopPasteMaskLayer.gtp
    b014d37d6f32bff84b2d2e2d4170faa751e282ba4bc71f91ef439a6587c0b59b  fab/gerber_TA6586/MiniSumo_TA6586-TopSilkLayer.gto
    b289c0f2f218ed8b88967c3ac1f8311e8212487bdeac3b98e164d454c91cc301  fab/gerber_TA6586/MiniSumo_TA6586-TopSolderMaskLayer.gts
    7007fba12d8e26d780b0bdb71a1cd010e26d68f8be122b0c76e6cb0565762c92  fab/gerber_TA6586/MiniSumo_TA6586-drill_report.txt
    0bc5264200c68eaa2a4decf68ba0d3df5be096204fe86daf480502bb1dc83754  fab/gerber_TA6586/MiniSumo_TA6586-job.gbrjob
    55d41a84ffef0a200908d85011a2fa3b4d0c9b0c1f33d8a12a3f5d3cf51ea7ef  fab/gerber_DRV8874/MiniSumo_DRV8874-B_Cu.gbl
    011141f0dcf58a91809e7326a9d13598964c633e5b57134fac8d90d67f759227  fab/gerber_DRV8874/MiniSumo_DRV8874-BoardOutLine.gm1
    2baa039f3b5b2a41e62600b54f4fe2ea8e99f3eedbc4c77c1f384cff53145086  fab/gerber_DRV8874/MiniSumo_DRV8874-BottomPasteMaskLayer.gbp
    4f1e36dd430244072cc4816323a9a40f700e69362951ddd49e4001f4c3fe1515  fab/gerber_DRV8874/MiniSumo_DRV8874-BottomSilkLayer.gbo
    5104054ee82e853c4f234f775923210b03437df514699d59b62c965796bb7d32  fab/gerber_DRV8874/MiniSumo_DRV8874-BottomSolderMaskLayer.gbs
    004ef18241fe7a80cc9e0f61047dc1452caddfe69a1ccf8c35a1f3fa3d19110d  fab/gerber_DRV8874/MiniSumo_DRV8874-F_Cu.gtl
    1034e7c718ee0b7a60324212a5c7a24bfe220adfa88f751340bb07d71e6643c9  fab/gerber_DRV8874/MiniSumo_DRV8874-Inner1.g1
    e9170d87912aed3e8f658e12c8aca34eb8fc3cb943ae301e92461fa753c8b66e  fab/gerber_DRV8874/MiniSumo_DRV8874-Inner2.g2
    d1cabce1036c0bbb99d9b400de05cb20f39597b69558ecde0d48877fdf2d7447  fab/gerber_DRV8874/MiniSumo_DRV8874-NPTH-drl_map.pdf
    f0273c1a21fd4663893abd5b92c14b2c17c0a7fe2d4c4c2ce15a0587149784a6  fab/gerber_DRV8874/MiniSumo_DRV8874-NPTH.drl
    c1170a7b5bb8517ae98c4b2da844a0d1771ea808d92ad97e54252fbd9772438e  fab/gerber_DRV8874/MiniSumo_DRV8874-PTH-drl_map.pdf
    900a987e574084069d6fd5a91c58b865076992a27cb99ef34e3d9f49198a7849  fab/gerber_DRV8874/MiniSumo_DRV8874-PTH.drl
    188fd21a9b30c5e3629087fa7f15276575e83fee1377816c50e64926e111953d  fab/gerber_DRV8874/MiniSumo_DRV8874-TopPasteMaskLayer.gtp
    47bd76cf1dab02776cbdbb1be32a596029d508422053a10e4f5f791c83abd4b4  fab/gerber_DRV8874/MiniSumo_DRV8874-TopSilkLayer.gto
    73bc8834713e2d00ecbec2758a3a39941e4abffa513ae67f499ee1ee86d6a418  fab/gerber_DRV8874/MiniSumo_DRV8874-TopSolderMaskLayer.gts
    55ea057f4c1b897e373076562441793f69eef6671e779cfbdb13c778e40a2c0a  fab/gerber_DRV8874/MiniSumo_DRV8874-drill_report.txt
    17489f4dc886f85316ebd2067f0a7bcd0d86969adcbbc789bd0c22f09d8f2368  fab/gerber_DRV8874/MiniSumo_DRV8874-job.gbrjob
    158be9c7d1ed576eb4935a5bd9ddfeae44607b155ad17f7ebe494cca3975f9ea  panel/MiniSumo_panel.kicad_pcb
    24ff00bb0d00f91a772b1a2f57b4fdd3583c60332d0e24e623746fdd79950905  fab/.work/panel6/MiniSumo_panel.kicad_pcb
    27d69c87a70b748db49c7a6be11d33f702ff4609d787fe0834eaadc09d0d94cc  boards/TA6586/MiniSumo_TA6586.kicad_pcb
    e269009fdeb64ba187447ea00a45e7c0c1b2bb2f9e2c1272add7560dbdabc993  boards/DRV8874/MiniSumo_DRV8874.kicad_pcb
