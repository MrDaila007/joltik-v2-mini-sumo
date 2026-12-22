# Joltik V2 Rev 2.1: scenario B quote package (two boards ordered separately, no panel)

DRAFT, for a price estimate only. Not a production release (no independent review of these Gerbers). Nothing was ordered, committed or edited in the board/project files. Labels: [M] measured from files/tool output, [U] unverified, [D] owner decision.

Source: `boards/TA6586/MiniSumo_TA6586.kicad_pcb` and `boards/DRV8874/MiniSumo_DRV8874.kicad_pcb` as in the working tree at export time (git HEAD plus no local changes to boards [M, `git status`]). KiCad 10.0.9.

## Contents (each board folder is zipped as `MiniSumo_<BOARD>_quote.zip`)
- `<BOARD>/MiniSumo_<BOARD>_gerber_drill.zip`: 15 files, 4 layers (F_Cu, Inner1, Inner2, B_Cu, paste/silk/mask both sides, BoardOutLine, PTH/NPTH drill, drill report, job file). Loose copies plus drill map PDFs in `<BOARD>/gerber_drill/`.
- `<BOARD>/assembly/`: `*_JLCPCB_BOM_SMD.csv`, `*_JLCPCB_CPL_SMD.csv`, `*_handsolder_THT.csv`, `*_DNP.csv`, `*_BOM_full.csv`.
- Script: `fab/make_assembly_split.py <BOARD>` (a small separate script; `make_assembly.py` runs at import and is panel-specific). Inputs and work copies are in `fab/.work/split_<BOARD>/` (do not commit).

## How the Gerbers were made
Per-board **work copy** (the source file is untouched; diff = 19 lines [M]): stackup block (1.6 mm, 35 um outer / 17.5 um inner copper = 1 oz / 0.5 oz, finish "HASL lead-free" [D]) copied from the panel work copy, and `aux_axis_origin` set to (106.0582, 120.353), the lower-left corner of the outline centreline. Then `kicad-cli pcb export gerbers --check-zones --subtract-soldermask --use-drill-file-origin --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts`, `export drill --excellon-separate-th --drill-origin plot`, job file via `pcbnew.GERBER_JOBFILE_WRITER` (same as `.work/regen.sh` + `mkjob.py`); inner files renamed `-Inner1.g1`/`-Inner2.g2` before the job file was written.

Measured [M] (gerbonara 1.5.0, temp venv outside the repo):
- Outline (Edge.Cuts centreline) X 0..80.022, Y 0..38.052 mm, i.e. 80.02 x 38.05 mm (80.28 x 38.31 including the 0.254 mm line width). Both boards identical. Only the single board outline; no rails, bites or tooling holes.
- Job file: 4 layers, 1.6 mm, finish "HASL lead-free", outer 0.035 / inner 0.0175 mm copper thickness present (2 + 2 entries).
- NPTH holes at X 2.553/77.551, Y 10.606/35.625: origin is the board corner (drill and Gerber share it).
- Copper regions (pours and teardrops are in the Gerbers; same counts as the earlier verified refill): TA6586 F.Cu 153, Inner1 1, Inner2 31, B.Cu 128. DRV8874 F.Cu 143, Inner1 1, Inner2 42, B.Cu 123. F.Cu/B.Cu equal the earlier per-board refilled counts, and their sum equals the panel counts (296 / 251) [M]. Teardrop zones in the board files: TA6586 88 F + 75 B, DRV8874 88 F + 79 B (from fab/README.md, file text).
- Not done: no DRC re-run on the work copies (the boards are unchanged, DRC gate is in `fab/README.md`); no viewer/CAM check [U].

## Assembly (JLCPCB, own designators, no panel renumbering)
Rules identical to `make_assembly.py`: factory set = SMD footprints, not DNP, excluding TP/JP/Hole_ entries; DNP C14, R9, R10 on both boards; LCSC override C32 -> C5449000; DRV8874PWPR U6/U7 (DRV8874 board) in the hand list; Hanxia KEY parts C49234124 stay in the BOM (JLCPCB showed them as not selectable [U]: expect a substitute or hand-solder). CPL: kicad-cli pos in the same origin as the Gerbers, JLC offsets SOT-23 +180, TSOT-23 +270 (C2071056 preview correction 2026-12-22), TSSOP/HTSSOP +270, VSSOP-10 +270, CP_Elec none (audit correction), bottom = (180 - rot + offset) mod 360. LCSC picks from `assembly/lcsc_picks.csv` mapped panel designator -> own designator (DRV8874: number + 100).

Cross-check [M]: all 104 per-board CPL rows equal the panel JLCPCB CPL in layer, rotation and BOM LCSC code, X identical, Y shifted by a constant per board (TA6586 +45.052, DRV8874 +5.0 in the panel). The rotation risks in `assembly/CPL_rotation_audit.md` (electrolytics, bottom ICs, D1/D101, buttons) apply unchanged [U].

| | A: panel (1 order) | B: TA6586 | B: DRV8874 | B total |
| --- | --- | --- | --- | --- |
| PCB designs / files | 1 (80.02 x 88.10 mm) | 1 (80.02 x 38.05) | 1 (80.02 x 38.05) | 2 |
| SMD parts placed by factory | 104 | 51 | 53 | 104 |
| top / bottom | 51 / 53 | 25 / 26 | 26 / 27 | 51 / 53 |
| BOM lines | 28 | 23 | 24 | 47 (two BOM files, 2 order lines each) |
| Unique LCSC codes | n/a (not counted) | 22 | 23 | see note |
| Hand-solder (not in BOM/CPL) | 24 | 12 | 12 | 24 |
| DNP | 6 | 3 | 3 | 6 |
| Known Extended (LCSC-code based) | 4 codes | 3: C3445246, C81464, C7394021 | 3: C3445246, C107147, C7394021 | 5 distinct codes (C81464 only TA, C107147 only DRV) |
| Known Basic | 8 lines | 7 lines | 8 lines | |
| Type unknown (not in lcsc_picks.csv) | 16 lines | 13 lines | 13 lines | |

Notes: Extended types are known only where `lcsc_picks.csv` has a verdict; "unknown" is not Basic. Under B each Extended code is a fee/feeder charge per assembly order (two orders, so shared codes C3445246 and C7394021 are paid twice) [U: fee rules are JLCPCB's, not looked up]. Unique-code count for B is a sum per board; the same code on both boards is not deduplicated. Panel Extended/Basic/unknown from `quote/QUOTE_REQUEST.md` (12 known of 28 lines). The A "DNP 6" is C14, C114, R9, R10, R109, R110. Hand-solder in B: 12 each: RP2040-Zero U15, HC-06 U13, OLED socket DP0, headers 3.3V_SEN/5V_SEN/START_MODULE, TSOP, XT30U, M1/M2 wire pads, U6/U7 (DIP-8 on TA6586; DRV8874PWPR on DRV8874).

## SHA-256 of the zips [M]
- `TA6586/MiniSumo_TA6586_gerber_drill.zip`: d0148fca5848d096271e6924001d5f1c3051d591e0de7e15b98f029c8945cc56
- `DRV8874/MiniSumo_DRV8874_gerber_drill.zip`: 30939ea4d3b5849ce061c7887e3fd07990e36fea203fd844f7a82183a9dac873
- `MiniSumo_TA6586_quote.zip` (whole board folder, includes the gerber zip and this README as of packaging): 8d5fe12f93ea22dcc941d8f834f5297d68a83b4ca4a64c2b56e0d357d6a9bbdb
- `MiniSumo_DRV8874_quote.zip` (whole board folder, includes the gerber zip and this README as of packaging): d22de0d3e76bf148860670e8e15b577d5030a51c515da69496e63c02d9e9459e

The quote zips contain a copy of this README that lists only the gerber-zip hashes (a zip cannot contain its own hash).
