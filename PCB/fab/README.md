# Joltik V2 Rev 2.1 fabrication outputs (DRAFT export, not a production release)

> 2026-12-21 update: BOM/CPL now have 106 SMD parts (U106/U107 DRV8874 are hand-soldered, see MORNING_CHECKLIST.md item 8). Older counts below (108/22) are stale.

Generated 2026-12-21 by the Manufacturing Engineer role from `panel/MiniSumo_panel.kicad_pcb` (sha256 `ec09a46e...`, full value in the hash table; re-exported 2026-12-21 from the current boards (through commit deb0397: "2S ONLY" silk on the TA6586 bottom, D101 populated) and the rebuilt panel) built by `scripts/panelize.py`. No `.kicad_pcb`/`.kicad_pro` was edited. Nothing was ordered.

**Status: DRAFT.** DRC gate passed (measured, below) but no independent review (Verification role) of these files exists; the Gerbers were only checked visually with a Python renderer. Per `AGENTS.md` this is not a production release.

**TA6586 board: 2S only (silk text "2S ONLY" on the bottom).**

Note: for C14/C114 and the ten SN74LVC1G17 the BOM MPN/Manufacturer columns still name the original parts (Panasonic EEE-FK1E471P, TI) while the LCSC code is the picked substitute (C3445246, UMW C7394021). JLCPCB matches on LCSC; PCBWay/Elecrow match on MPN, so review those two columns before sending the MPN-based BOMs.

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
| `assembly/panel_missing_LCSC.csv` | 18 hand parts without an LCSC code (all SMD parts now have one, see `lcsc_picks.md`) |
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
2. JLCPCB: upload Gerber zip, enable assembly, both sides, upload `panel_JLCPCB_BOM_SMD.csv` (Comment, Designator, Footprint, "LCSC Part #") and `panel_JLCPCB_CPL_SMD.csv` (Designator, Mid X, Mid Y, Layer, Rotation). Every CPL designator is in the BOM. All 108 SMD parts now carry an LCSC code, taken from `assembly/lcsc_picks.csv` (owner picks, e.g. UMW C7394021 for SN74LVC1G17, C3445246 for all six 470 uF); part checks are listed in `lcsc_picks.md` and the datasheets were not compared.
3. PCBWay: `panel_PCBWay_BOM_SMD.csv` (Line#, Qty, Designator, MPN, Manufacturer, Description, Package, Type). Turnkey sourcing is by MPN; lines without MPN (generic R/C) need the value and package, which are in Description/Package. Use `panel_PCBWay_CPL_SMD.csv`. Panel: use the "Different design in panel" option (2 designs).
4. Elecrow: the Elecrow BOM template is **not documented in any skill and was not seen**; `panel_Elecrow_BOM_SMD.csv` is a generic MPN/LCSC layout. Re-map into Elecrow's template when it is available.
5. DNP (not in any BOM/CPL, not populated): R9, R10 (TA6586 I2C pull-ups) and R109, R110 (DRV8874 copies of the same). Owner decision: they stay DNP until the OLED module pull-ups are measured. D101 (SMBJ15A clamp, DRV8874) is now populated (DNP removed in commit 27a3bcb) and is in the SMD BOM/CPL (bottom side, LCSC C188412 from the board field). The TA6586 board has no clamp (2S only, owner decision).
6. Included as requested: R5, R6 (10R, 0603, top), C38 (100nF 50V, 0603, top), C14 (470uF 25V electrolytic, bottom, C3445246 pick). DRV8874 refs are +100 (R105, R106, C114 ...).
7. Not placed (no part): test points TP*, solder jumpers JP1/JP2/JP101/JP102 (set by hand), fiducials, mounting/tooling holes.

## Hand-solder list (`panel_handsolder_THT.csv`, per panel)

`panelize.py` now gives every panel reference a unique name: DRV8874 refs are +100 for letter+digit refs and carry a `_2` suffix otherwise (TSOP / TSOP_2, XT30U / XT30U_2, 3.3V_SEN / 3.3V_SEN_2, 5V_SEN / 5V_SEN_2, START_MODULE / START_MODULE_2). The hand-solder CSV uses these panel refs plus a Board column (assigned by Y position). Other hand parts: U6, U7 (TA6586 DIP-8, C128851), U13/U113 (HC-06), U15/U115 (RP2040-Zero), DP0/DP100 (OLED), M1, M2, M101, M102 (JST XH 2-pin). The `KiKit_MB_*` bite footprints (28), `KiKit_TO_*`, `Hole_*`, fiducials and TP*/JP* are excluded from every BOM and CPL (checked: no KiKit row in any assembly file; BOM and CPL designator sets are identical, 107 each).

## Caveats on the CPL (unverified, no sample assembly done)

- Positions are kicad-cli values (mm, aux origin). The JLCPCB CPL now has a rotation table and bottom-side formula applied (see `assembly/CPL_rotation_audit.md`; raw values in `panel_KiCad_raw_CPL_SMD.csv`); PCBWay/Elecrow CPLs stay raw. Older note, before the table existed: no JLCPCB rotation-offset table was applied; the skill notes JLCPCB uses different rotation conventions for some packages. **Check every polarised part in the fabricator's placement preview**: U16-U24, U116-U124 (SOT-23-5 and TSSOP/VSSOP ICs), U17, U18/U118 (TSOT-23-6), U19/U119 (VSSOP-10), U106/U107 (HTSSOP-16 EP), U124/U24, Q1, D101, L1/L101, KEY1/3/101/103 and electrolytics C11, C13, C14, C111, C113, C114 (polarity).
- 59 of 108 parts are on the bottom side. Bottom rotation and X mirroring conventions are the most common source of 180-degree errors: confirm in the preview for each bottom IC and electrolytic.
- Coordinates are in the panel frame. Fiducial positions are in the Gerbers only (not in CPL).
- Footprints with a 3D-model or footprint-library warning (38 lib_footprint_issues) are unrelated to placement but mean the libraries `BackupProjects_...import-fps` and `MiniSumo_Motor` were not in the CLI's table.

## Parts without LCSC number

SMD: none left. Hand-solder parts still without one (18): 3.3V_SEN x2, 5V_SEN x2 (headers), DP0/DP100 (OLED), M1/M2/M101/M102 (JST XH), START_MODULE x2, U13/U113 (HC-06), U15/U115 (RP2040-Zero), XT30U x2 (XT30U-M). Listed in `assembly/panel_missing_LCSC.csv`; nothing guessed. The generic passives and ICs got LCSC codes via `lcsc_picks.md` (live LCSC API lookup, stock and package from the listing, not datasheet-checked). The SN74LVC1G17 pick is a third-party clone (TI original out of stock) and the 22 nF 0805 is an Extended part.

## Open items

1. Independent review of the export is missing (Verification role); status stays DRAFT.
2. Mouse bites: now 28 NPTH holes of 0.5 mm at 1.0 mm pitch (measured in `MiniSumo_panel-NPTH.drl`, rows at Y 43.05 and 45.05, two 7-hole groups each at two tabs). Whether the fabricators accept 0.5 mm NPTH bites on a 6 mm tab, and the 0.5 mm hole against their minimum for NPTH, is **unverified**; ask. The solid joint between each board and the top/bottom rail (no bites there) is as designed by the panel script: remove the rails by hand.
3. Gerbers were opened with a Python renderer (see Gerber check), not a fabricator viewer; check in the fabricator's online viewer or GerbView too, especially the narrowed mask openings (0.24 mm, Elecrow bridge 0.25 mm unverified) and the U13 pad 1 distance to outline (0.6585 mm < 0.7 mm rule, from the decision note, not re-measured here).
4. SMD-only assembly acceptance, per-fabricator Elecrow BOM template, and prices are unconfirmed.
5. Surface finish chosen by the owner: HASL lead-free (written into the panel job file).
6. Duplicate designators on THT parts (see hand-solder list).
7. JLCPCB CPL rotation table comes from third-party rules and is unverified on a real order; D_SMB, L_APV_PNR4020 and the Hanxia key footprints have no published rule and stay raw (see `assembly/CPL_rotation_audit.md`).
8. TA6586 board: 2S only (silk text "2S ONLY" on the bottom, commit deb0397). No clamp on that board.

## Gerber check (measured: files parsed and rendered)

gerbv and a kicad-cli Gerber renderer are not installed. I parsed `gerber_panel/` with gerbonara 1.5.0 (installed in a temp venv outside the repo): it read all 11 layers (top/bottom/inner_1/inner_2 copper, masks, silk, paste, outline) and both drill files. PNGs in `reports/`: `gerber_panel_top.png`, `gerber_panel_bottom.png` (mask-opening view), `gerber_panel_inner1.png`, `gerber_panel_inner2.png`, `gerber_panel_outline.png`. Seen: 4 corner tooling holes and 3 fiducials on the rails, two boards with rounded corners separated by a 2 mm gap, two 6 mm tabs across the gap with a row of bite holes on each side (the 4 x 7 bites match the NPTH file), boards joined to the top/bottom rails. Not seen / not done: a mask-vs-copper overlay check and a fabricator CAM check.


## Hashes (sha256)
    4467435b2ce0e35d54dca02b9b8d932ac3f617c462111f2e3f9606e65e8cc104  fab/MiniSumo_DRV8874_gerber_drill.zip
    1a72f468c052416939e5c96bb405c8ad0353658276f73a5e9e7eee11f4bfcaeb  fab/MiniSumo_panel_gerber_drill.zip
    84d557e52109ae7a24c4330f35447e3d0e2799ecc9180e3bb09f543e8c9d951a  fab/MiniSumo_TA6586_gerber_drill.zip
    f07db57fcf1d76dd10ddac71c8f19a150895e2b8a45ca3a30e40a4acee64a24a  fab/assembly/lcsc_picks.csv
    ec2d1c15072bdff3581413229e015a8a5799b37f4e6f6ae1704fd73a6242977b  fab/assembly/panel_BOM_full.csv
    779c841b85d4fed9dd8ad62a60ae6a862b6bb87054b88a56c0199f9e081416ad  fab/assembly/panel_DNP.csv
    888f694da8f6f94110a2f0d94633ec9d41af7aff31a6f1addefc75b9aa23d8d7  fab/assembly/panel_Elecrow_BOM_SMD.csv
    a0a90b25ad74e6b3702623b3d4a091020195084cacefd4c3786e21b51c6d7d1c  fab/assembly/panel_Elecrow_CPL_SMD.csv
    993a78c6acfa177402b2a52897831e68f45a6007d9b60b1e0a5cc5fe0f31d9cc  fab/assembly/panel_handsolder_THT.csv
    9b33fa0a76c01af0ca5ee060c29c28394b410e8931ac5b90d3be1f1fb70dac28  fab/assembly/panel_JLCPCB_BOM_SMD.csv
    ff069f848a7ce6b197b69a073bba800cf297555b7ca8f044793e5fdb8bd75638  fab/assembly/panel_JLCPCB_CPL_SMD.csv
    a0a90b25ad74e6b3702623b3d4a091020195084cacefd4c3786e21b51c6d7d1c  fab/assembly/panel_KiCad_raw_CPL_SMD.csv
    84f1f317833ecdb7324a28d937bd6b8d11311427bff8de932eb651d1bda53300  fab/assembly/panel_missing_LCSC.csv
    504a5ac11316133ac714f4a17c98ee04513ba75ee0e9c5df99f59d9a74b5af88  fab/assembly/panel_PCBWay_BOM_SMD.csv
    a0a90b25ad74e6b3702623b3d4a091020195084cacefd4c3786e21b51c6d7d1c  fab/assembly/panel_PCBWay_CPL_SMD.csv
    ce67255cfa719ebe683aea1461446980aabb44869a8cb9f7fa0da0e4deaf5c2e  fab/reports/MiniSumo_DRV8874.drc.json
    d565c80898ae64a074033520c00101552af39960aac27381101d0e6d8d3a8e00  fab/reports/MiniSumo_panel.drc.json
    1689f19c29d5b3ed9157ac10059be2d2a6bc27c7d5210fb6536955f605492864  fab/reports/MiniSumo_TA6586.drc.json
    a8feaf5bf55a73d125a0cbcaba8d6c6ea3474ae844fd7163c1098641f9fd6dc3  fab/reports/gerber_panel_bottom.png
    58f8a8170331a27cefce29a7baf54beb9e0785586f1ada78e487d181b88fb874  fab/reports/gerber_panel_inner1.png
    3b76f4427df20fa5ba2c23facf0a56dcaa69d74062510327200d8b1d46201e16  fab/reports/gerber_panel_inner2.png
    d590d8b76c2b412b76e798d4f5757dffbed1d9fea8494763c4afbc21a80bddc0  fab/reports/gerber_panel_outline.png
    94cabe7533565f6b79e7074fe86f3250faf4c542fdd518d4235c60f4c6a11bc8  fab/reports/gerber_panel_top.png
    67e5aa5dd1fd6faa65654a4a41be65b538ead131579c0188782f125941a83be8  fab/make_assembly.py
    ec09a46e08cde4226423b8dc4ed5b29763bf49812c03422eea2320890e024ac2  panel/MiniSumo_panel.kicad_pcb
    cda0469ffb996b9256b6d764a8f416aa2edf0c24d658aea89f9f1822771af0dd  boards/TA6586/MiniSumo_TA6586.kicad_pcb
    1badcc4f131b8bfc40454fd25ce6d492fba08aa6a6bbb438b2b9a990528a9c63  boards/DRV8874/MiniSumo_DRV8874.kicad_pcb
