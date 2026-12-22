# Rev 2.2 fabrication export: independent verification (2026-12-22)

Scope: exported files at HEAD a9876f7, branch rev2.2 (not the layout). Scripts and raw reports: `.work/verify_rev22_export/s/` (`cmp.py`, `bom.py`, `diff.py`, `trk.py`, `zips.py`, `drc_*.json`, `erc_*.json`). No tracked file was edited. Tools: kicad-cli 10.0.9, gerbonara + shapely in a scratch venv.

**Result: no blocker found in the export.** Not checked: any JLCPCB viewer or placement preview, live stock or price, datasheets, supplier package orientation.

## Blockers
None.

## Should fix
1. **TA6586 copper in the panel is not identical to the single TA6586 board.** Tracks (1471) and zone outlines, priorities and clearances match, but the refilled fill differs in the motor area: F.Cu 6.1 mm2 only on the board and 4.6 mm2 only in the panel (blobs up to 2.5 mm2 at about x 42-45, y 4-18 mm from the board's lower-left), B.Cu 2.6 / 2.4 mm2 (x 43-57). Probable cause (inferred, not proven): equal-priority zones of different nets overlap and the fill order follows the net names, which the panel prefixes. DRC is 0 errors, 0 unconnected on both. So the panel order is not exactly the reviewed copper; the split Gerbers are. Fix in a later layout revision with distinct zone priorities, or look at the motor pours in the JLCPCB viewer. DRV8874 differs only by 0.018 mm edge slivers.
2. **Panel DRC is weaker than board DRC and is not reproducible from git.** `panel/MiniSumo_panel.kicad_pro` and `.kicad_dru` are untracked. The panel project has only the Default class (no Power/Rail5V patterns), min via 0.55 (boards 0.7), hole-to-hole 0.35 (boards 0.45). Clearance is 0.2 mm in all classes, so no copper effect was found.
3. **TA6586 bottom drawing: the "Q1" reference is drawn over the SOT-23 pads and the pin 1 fill and is hard to read.** Smaller: "C39 0603" leader crosses the "C17 0805" label (C17 and C39 are neighbours, check the package before soldering); DRV8874 "R20 0603" runs into the logo art; DRV8874 "D1" sits over its pads.
4. **Stale text.** `fab/README.md` "Open" item 3 says no Rev 2.2 hand-part purchase list exists, but `selfbuild/purchase_rev22.{csv,md}` do (contents not verified here). The body of `assembly/CPL_rotation_audit.md` is still the Rev 2.1 audit (104 parts, CP_Elec +180).

## Notes
- C30, R30, U16, U20-U23 (both boards) and DRV8874 R18, R19 have no LCSC field on the board; codes come from `assembly/lcsc_picks.csv` and agree with the consolidation decision. The C7394021 row there links to C19829662 and says its details were not re-verified: check the part shown by JLCPCB.
- BOM comment for the merged switch line is "KEY0" although KEY3 is START (same part, cosmetic).
- KEY (C318884) and L1 rotations are raw KiCad values; no rule exists. All rotations of the moved ICs still need the placement preview (BROWSER_TASK_3).

## Evidence
### 1. Gerber and drill
- All 16 SHA-256 values in the README match (zips, BOM/CPL, board and panel files). 66 files inside the quote package and the two per-board quote zips are byte-identical to the files on disk or in the standalone Gerber zips.
- Each Gerber zip: 4 copper, 2 mask, 2 silk, 2 paste, outline, PTH, NPTH, job file, drill report.
- Fresh `kicad-cli pcb export gerbers --check-zones` of copies of the current panel and boards, compared object by object after the origin shift (tolerance 0.0016 mm): **0 differences on all 11 layers and both drill files** for panel, TA6586 and DRV8874.
- Outline centreline 80.022 x 88.10 mm (panel), 80.022 x 38.05 mm (boards). PTH / NPTH: panel 630 / 40, TA6586 296 / 4, DRV8874 334 / 4. Panel = sum of boards plus 4 tooling holes and 28 mouse bites.
- Job files: revision 2.2, 4 layers, green mask, white legend, HASL lead-free, 0.035 / 0.0175 / 0.0175 / 0.035 mm.
- Panel vs boards: 66 and 68 footprints have one constant offset each, with equal value, footprint, side, rotation, DNP, LCSC, Assembly and MPN.

### 2. BOM and CPL (panel 59, TA6586 29, DRV8874 30 rows)
- Placed set = top SMD without DNP and `Assembly=HAND`. No bottom, HAND, DNP or through-hole part is placed.
- BOM designators = CPL designators, no duplicates, quantity per line = CPL count. Lines 18 / 16 / 16.
- Every CPL X/Y equals the board anchor, lies within 0.25 mm of the pad-bbox centre, and each pad has its F.Cu flash and (where on F.Paste) paste flash in the delivered Gerbers. All rows checked, not a sample.
- Rotation recomputed from board orientation + offset (SOT-23 +180, TSOT-23 +270, TSSOP +270, VSSOP +270, others 0): all rows match.
- LCSC matches the board field where present, else `lcsc_picks.csv`; C13585, C1729, C318884, C14663, C25804 as decided. C11/C13 and DRV8874 U6/U7 are not placed.

### 3. Completeness

| | parts | placed | hand | DNP |
|---|---|---|---|---|
| Panel | 134 | 59 | 69 (41 bottom SMD, 6 top SMD, 22 THT/modules/wires) | 6 |
| TA6586 | 66 | 29 | 34 | 3 (C14, R9, R10) |
| DRV8874 | 68 | 30 | 35 | 3 |

Sets are disjoint, their union is every board footprint except TP, JP, holes, KiKit items; `BOM_full` classes agree.

### 4. Bottom assembly drawings
Rendered both. All 23 TA6586 and 24 DRV8874 bottom parts (including DNP, crossed) are labelled. Readability exceptions in should-fix 3.

### ERC / DRC (rerun on scratch copies, refilled zones, parity for boards)
0 errors, 0 unconnected, 0 parity for panel and both boards; ERC 0 errors. Warnings: library-link/footprint and, on TA6586 and panel, cosmetic silk. Library warning counts differ from the README because the scratch copies lack the local libraries.
