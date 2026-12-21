# Joltik V2 Rev 2.1 fabrication outputs (DRAFT export, not a production release)

Generated 2026-12-21 by the Manufacturing Engineer role from `panel/MiniSumo_panel.kicad_pcb` (sha256 `7cdac537...`, full value in the hash table; re-exported 2026-12-21 from the DRV8874 board after commit 27a3bcb (D1/D101 populated) and the rebuilt panel; TA6586 board unchanged since round 4) built by `scripts/panelize.py`. No `.kicad_pcb`/`.kicad_pro` was edited. Nothing was ordered.

**Status: DRAFT.** DRC gate passed (measured, below) but no independent review (Verification role) of these files exists; the Gerbers were only checked visually with a Python renderer. Per `AGENTS.md` this is not a production release.

## Gate results (measured, `kicad-cli pcb drc --severity-all --all-track-errors --refill-zones`, KiCad 10.0.9)

| Board | Errors | Unconnected | Parity | Warnings |
| --- | ---: | ---: | ---: | --- |
| panel | 0 | 0 | 0 | 55: 38 lib_footprint_issues (footprint libs not in config), 2 lib_footprint_mismatch (R4, R104), 11 silk_over_copper, 3 silk_overlap, 1 silk_edge_clearance (R105) |
| TA6586 | 0 | 0 | 0 | 9 lib_footprint_mismatch |
| DRV8874 | 0 | 0 | 0 | 9 lib_footprint_mismatch |

Reports: `reports/*.drc.json` (re-run on the round-4 files, results unchanged: same 0 errors and same warning counts). Panel DRC ran on the panel file, which has no schematic (parity is trivially 0 there; board parity is from the per-board runs).

## Files

| Path | Content |
| --- | --- |
| `MiniSumo_panel_gerber_drill.zip` | Upload set for the panel: 11 Gerbers (RS-274X X2), job file, Excellon PTH + NPTH, drill report (15 files, flat) |
| `gerber_panel/` | Same files unzipped, plus drill map PDFs (not in the zip) |
| `MiniSumo_TA6586_gerber_drill.zip`, `gerber_TA6586/` | Per-board reference set |
| `MiniSumo_DRV8874_gerber_drill.zip`, `gerber_DRV8874/` | Per-board reference set |
| `assembly/panel_{JLCPCB,PCBWay,Elecrow}_BOM_SMD.csv` | SMD-only BOM for factory assembly, 108 parts in 30 lines |
| `assembly/panel_{JLCPCB,PCBWay,Elecrow}_CPL_SMD.csv` | SMD-only position file, 108 rows (identical content in all three; columns Designator, Mid X, Mid Y, Layer, Rotation) |
| `assembly/panel_handsolder_THT.csv` | 22 hand-solder parts (with a Board column) |
| `assembly/panel_DNP.csv` | 4 DNP parts |
| `assembly/panel_BOM_full.csv` | All 134 parts with class (SMD / HAND / DNP) |
| `assembly/panel_missing_LCSC.csv` | 80 SMD+hand parts without an LCSC field |
| `reports/gerber_panel_*.png` | Renders of the exported Gerbers (see Gerber check) |
| `make_assembly.py` | Builds `assembly/` from `.work/panel_fp.json` (footprint dump via `kicad-python`) and `.work/panel_pos_raw.csv` (`kicad-cli pcb export pos`) |
| `.work/` | Intermediates, including the work copy of the panel (see Origin and stackup). Do not commit |

Layer files in the panel zip: `F_Cu.gtl`, `Inner1.g1`, `Inner2.g2`, `B_Cu.gbl`, `F/B_Paste` (.gtp/.gbp), `F/B_Silkscreen` (.gto/.gbo), `F/B_Mask` (.gts/.gbs), `Edge_Cuts.gm1`, `PTH.drl`, `NPTH.drl`. Inner layers were renamed from KiCad's `In1_Cu`/`In2_Cu` to `Inner1.g1`/`Inner2.g2` (Elecrow FAQ: "G1/Inner1 second layer, G2/Inner2 third layer"); the job file was edited to match. Gerber X2 attributes still say Copper L2/L3. Silkscreen is clipped off exposed copper (`--subtract-soldermask`), zones refilled for the plot.

## Origin and stackup (how the panel files differ from the source file)

The panel `.kicad_pcb` has **no stackup block** (copper weight) and its aux origin is (100, 90), outside the board. To avoid editing it, Gerbers, drill and CPL were produced from a **copy** (`.work/panel4/`) with (a) stackup written by `set_stackup.mjs`: 1.6 mm, 35 um outer / 17.5 um inner copper (1 oz / 0.5 oz), HASL lead-free (owner decision), (b) aux origin set to the lower-left of the outline (0, 83.104). Geometry is identical to the source panel. Measured: Gerber Edge.Cuts spans X 0..80.022, Y 0..88.104 mm; NPTH tooling holes at (2.5, 2.5) and (77.522, 85.604), so Gerber, drill and CPL share one origin, Y up. Per-board sets use the board's own file with absolute origin and no stackup block (job file copper thickness not set): reference only.

Copper weight is recorded in the job file only. **Say "4 layer, 1 oz outer / 0.5 oz inner" in the order form**; also leave a comment that Inner1 = 2nd layer, Inner2 = 3rd layer.

## Order data (measured from files unless marked)

- Panel 80.02 x 88.10 mm (measured). `docs/review/rev21-fabrication-cost.md` says 90.02 x 88.10: that number is stale or wrong; re-quote with 80.02.
- Holes in the panel (from the drill report): PTH 0.30 (249), 0.40 (54), 0.80 (16), 0.889 (50), 0.914 (54), 0.95 (8), 1.00 (8), 1.016 (6), 2.5 (4) = 449 plated; NPTH 0.5 (28 mouse bites), 2.0 (4 tooling), 3.0 (8) = 40 unplated.
- Finish: HASL lead-free (owner decision). Copper 1 oz outer / 0.5 oz inner (owner decision).
- Smallest drill 0.30 mm, via 0.7/0.3 per `docs/fabrication-rules.md` (rules from the project, not re-measured here).

## Assembly instructions

1. Scope: factory places SMD only (108 parts, both sides: 49 top, 59 bottom), owner hand-solders THT. Whether each fabricator accepts SMD-only assembly with THT left out is **unconfirmed** (see cost note). Ask before ordering.
2. JLCPCB: upload Gerber zip, enable assembly, both sides, upload `panel_JLCPCB_BOM_SMD.csv` (Comment, Designator, Footprint, "LCSC Part #") and `panel_JLCPCB_CPL_SMD.csv` (Designator, Mid X, Mid Y, Layer, Rotation). Every CPL designator is in the BOM. 62 SMD BOM lines/parts have an empty LCSC column: fill from the JLCPCB parts library at upload; do not guess.
3. PCBWay: `panel_PCBWay_BOM_SMD.csv` (Line#, Qty, Designator, MPN, Manufacturer, Description, Package, Type). Turnkey sourcing is by MPN; lines without MPN (generic R/C) need the value and package, which are in Description/Package. Use `panel_PCBWay_CPL_SMD.csv`. Panel: use the "Different design in panel" option (2 designs).
4. Elecrow: the Elecrow BOM template is **not documented in any skill and was not seen**; `panel_Elecrow_BOM_SMD.csv` is a generic MPN/LCSC layout. Re-map into Elecrow's template when it is available.
5. DNP (not in any BOM/CPL, not populated): R9, R10 (TA6586 I2C pull-ups) and R109, R110 (DRV8874 copies of the same). Owner decision: they stay DNP until the OLED module pull-ups are measured. D101 (SMBJ15A clamp, DRV8874) is now populated (DNP removed in commit 27a3bcb) and is in the SMD BOM/CPL (bottom side, LCSC C188412 from the board field). The TA6586 board has no clamp (2S only, owner decision).
6. Included as requested: R5, R6 (10R, 0603, top), C38 (100nF 50V, 0603, top), C14 (470uF 25V electrolytic, bottom, no LCSC). DRV8874 refs are +100 (R105, R106, C114 ...).
7. Not placed (no part): test points TP*, solder jumpers JP1/JP2/JP101/JP102 (set by hand), fiducials, mounting/tooling holes.

## Hand-solder list (`panel_handsolder_THT.csv`, per panel)

`panelize.py` now gives every panel reference a unique name: DRV8874 refs are +100 for letter+digit refs and carry a `_2` suffix otherwise (TSOP / TSOP_2, XT30U / XT30U_2, 3.3V_SEN / 3.3V_SEN_2, 5V_SEN / 5V_SEN_2, START_MODULE / START_MODULE_2). The hand-solder CSV uses these panel refs plus a Board column (assigned by Y position). Other hand parts: U6, U7 (TA6586 DIP-8, C128851), U13/U113 (HC-06), U15/U115 (RP2040-Zero), DP0/DP100 (OLED), M1, M2, M101, M102 (JST XH 2-pin). The `KiKit_MB_*` bite footprints (28), `KiKit_TO_*`, `Hole_*`, fiducials and TP*/JP* are excluded from every BOM and CPL (checked: no KiKit row in any assembly file; BOM and CPL designator sets are identical, 107 each).

## Caveats on the CPL (unverified, no sample assembly done)

- Positions are kicad-cli values (mm, aux origin). The JLCPCB CPL now has a rotation table and bottom-side formula applied (see `assembly/CPL_rotation_audit.md`; raw values in `panel_KiCad_raw_CPL_SMD.csv`); PCBWay/Elecrow CPLs stay raw. Older note, before the table existed: no JLCPCB rotation-offset table was applied; the skill notes JLCPCB uses different rotation conventions for some packages. **Check every polarised part in the fabricator's placement preview**: U16-U24, U116-U124 (SOT-23-5 and TSSOP/VSSOP ICs), U17, U18/U118 (TSOT-23-6), U19/U119 (VSSOP-10), U106/U107 (HTSSOP-16 EP), U124/U24, Q1, D101 (DNP), L1/L101, KEY1/3/101/103 and electrolytics C11, C13, C14, C111, C113, C114 (polarity).
- 59 of 108 parts are on the bottom side. Bottom rotation and X mirroring conventions are the most common source of 180-degree errors: confirm in the preview for each bottom IC and electrolytic.
- Coordinates are in the panel frame. Fiducial positions are in the Gerbers only (not in CPL).
- Footprints with a 3D-model or footprint-library warning (38 lib_footprint_issues) are unrelated to placement but mean the libraries `BackupProjects_...import-fps` and `MiniSumo_Motor` were not in the CLI's table.

## Parts without LCSC number (looked up in schematic/board fields only; nothing guessed)

| Class | Value | Footprint | MPN | Designators |
| --- | --- | --- | --- | --- |
| SMD | 100nF | C_0805 | - | C9, C10, C15-C18, C26-C29, C31, C109, C110, C115-C117, C119, C121, C122, C126-C129, C131 |
| SMD | 470uF 25V | CP_Elec_10x10.5 | EEE-FK1E471P | C14, C114 |
| SMD | 1uF | C_0805 | - | C30, C130 |
| SMD | 22nF | C_0805 | - | C118, C120 |
| SMD | MMBT3904 | SOT-23 | MMBT3904LT1G | Q1 |
| SMD | 10k | R_0805 | - | R2, R8, R102, R108 |
| SMD | 0R | R_0603 | - | R16, R116 |
| SMD | 10k | R_0603 | - | R18-R22, R24, R121-R123 |
| SMD | 100k / 100R / 2.2k / 12k | R_0603 | - | R23 / R30, R130 / R118, R119 / R120 |
| SMD | SN74LVC1G17 | SOT-23-5 | SN74LVC1G17DBVR | U16, U20-U23, U116, U120-U123 |
| HAND | headers, OLED, JST XH, HC-06, RP2040-Zero, XT30U-M | various | partly | see `panel_missing_LCSC.csv` |

Note the footprint-only parts (0805 caps/resistors) also have no MPN: on PCBWay and Elecrow they need a chosen part. C11/C13/C111/C113 use FZ470UF25V90RV0113 (C3445246) while C14/C114 use EEE-FK1E471P on the same footprint: confirm the mix is intended.

## Open items

1. Independent review of the export is missing (Verification role); status stays DRAFT.
2. Mouse bites: now 28 NPTH holes of 0.5 mm at 1.0 mm pitch (measured in `MiniSumo_panel-NPTH.drl`, rows at Y 43.05 and 45.05, two 7-hole groups each at two tabs). Whether the fabricators accept 0.5 mm NPTH bites on a 6 mm tab, and the 0.5 mm hole against their minimum for NPTH, is **unverified**; ask. The solid joint between each board and the top/bottom rail (no bites there) is as designed by the panel script: remove the rails by hand.
3. Gerbers were opened with a Python renderer (see Gerber check), not a fabricator viewer; check in the fabricator's online viewer or GerbView too, especially the narrowed mask openings (0.24 mm, Elecrow bridge 0.25 mm unverified) and the U13 pad 1 distance to outline (0.6585 mm < 0.7 mm rule, from the decision note, not re-measured here).
4. SMD-only assembly acceptance, per-fabricator Elecrow BOM template, and prices are unconfirmed.
5. Surface finish chosen by the owner: HASL lead-free (written into the panel job file).
6. Duplicate designators on THT parts (see hand-solder list).
7. 62 SMD parts have no LCSC number; rotation table not applied.

## Gerber check (measured: files parsed and rendered)

gerbv and a kicad-cli Gerber renderer are not installed. I parsed `gerber_panel/` with gerbonara 1.5.0 (installed in a temp venv outside the repo): it read all 11 layers (top/bottom/inner_1/inner_2 copper, masks, silk, paste, outline) and both drill files. PNGs in `reports/`: `gerber_panel_top.png`, `gerber_panel_bottom.png` (mask-opening view), `gerber_panel_inner1.png`, `gerber_panel_inner2.png`, `gerber_panel_outline.png`. Seen: 4 corner tooling holes and 3 fiducials on the rails, two boards with rounded corners separated by a 2 mm gap, two 6 mm tabs across the gap with a row of bite holes on each side (the 4 x 7 bites match the NPTH file), boards joined to the top/bottom rails. Not seen / not done: a mask-vs-copper overlay check and a fabricator CAM check.


## Hashes (sha256)
    7ff01966c26093227992d7d5df1ec09e14a71b81d1c1b4154e4f4e5b87a6e8be  fab/MiniSumo_DRV8874_gerber_drill.zip
    6bd0847c7d1e5d8f7b2e5ee2704c4842de0bca1793356c9fbc3ee2a560b635d5  fab/MiniSumo_panel_gerber_drill.zip
    d1e64a7777e2514fa2cb9ecbe26ffefbd9c863f796d46a45ced8444c39e7e420  fab/MiniSumo_TA6586_gerber_drill.zip
    eea4dd3114c2c14b112072dc0b16d3e02bec138dd35f45070aca5cfee04e5e4b  fab/assembly/panel_BOM_full.csv
    779c841b85d4fed9dd8ad62a60ae6a862b6bb87054b88a56c0199f9e081416ad  fab/assembly/panel_DNP.csv
    e46a106cb0b3788d3f01e97b4fa91ddbed6b43dc29aaef2354dac0b158c5cd74  fab/assembly/panel_Elecrow_BOM_SMD.csv
    a0a90b25ad74e6b3702623b3d4a091020195084cacefd4c3786e21b51c6d7d1c  fab/assembly/panel_Elecrow_CPL_SMD.csv
    993a78c6acfa177402b2a52897831e68f45a6007d9b60b1e0a5cc5fe0f31d9cc  fab/assembly/panel_handsolder_THT.csv
    7ca79f15bc87ad0f6cc8dacf0eb685a23f5b759c178129e4d61f0da0b31cc313  fab/assembly/panel_JLCPCB_BOM_SMD.csv
    a0a90b25ad74e6b3702623b3d4a091020195084cacefd4c3786e21b51c6d7d1c  fab/assembly/panel_JLCPCB_CPL_SMD.csv
    10d61fc358da02e7945f2acdf87686d9bd81fc1150c8b704ea527617ec470639  fab/assembly/panel_missing_LCSC.csv
    4d114d0170191e91bb9e9dc2df4ff318c087663f709f454050ad775e4cf9b26d  fab/assembly/panel_PCBWay_BOM_SMD.csv
    a0a90b25ad74e6b3702623b3d4a091020195084cacefd4c3786e21b51c6d7d1c  fab/assembly/panel_PCBWay_CPL_SMD.csv
    f5b99da4b98851da8daa31667785940c724dd518d8358a4172a2d7c98e42b759  fab/reports/MiniSumo_DRV8874.drc.json
    c79b47e79982d119f69b9de14cc15fb9d5e3f0f5ff2942cc822cbdf6057177ac  fab/reports/MiniSumo_panel.drc.json
    5928c1c9eea78ab656aee2d1140638be61873e0e357b0a53b309a30451550152  fab/reports/MiniSumo_TA6586.drc.json
    9c2b4d6b47b4c7d889b20c57f5c4b9e23227fe5b1d66e93e8537436f941a2f69  fab/reports/gerber_panel_bottom.png
    d800036c26f3501c3f3c87d45aaf23693ae4684e3decb73fcbf65b534e088f5d  fab/reports/gerber_panel_inner1.png
    9d7ee3c2ffcddb6ed85c7e95b6b07253091200eb4d65d745695c1c925bf7e23a  fab/reports/gerber_panel_inner2.png
    12b9cf0d697470385133a90480661c49e3bb0753a1729cdcaccc5ea6d8894286  fab/reports/gerber_panel_outline.png
    367893a002d529a4ce5f6c015068e061994fd167079dda04f6cd53dc1d8a3710  fab/reports/gerber_panel_top.png
    001f2dccfd54bce8cfcd4a6dbfed61ea87f290ebb9858b6ca5c4e883a7f5cd3e  fab/make_assembly.py
    7cdac537ae5400c5ce0bb94a3c92d87c2a10c59653a50322d0f69f624d50f6a2  panel/MiniSumo_panel.kicad_pcb
    2e17f0a4440df0c74c0a57bce6ba7a4029f2e66a609d3c906efbe75e7298da5f  boards/TA6586/MiniSumo_TA6586.kicad_pcb
    1badcc4f131b8bfc40454fd25ce6d492fba08aa6a6bbb438b2b9a990528a9c63  boards/DRV8874/MiniSumo_DRV8874.kicad_pcb
