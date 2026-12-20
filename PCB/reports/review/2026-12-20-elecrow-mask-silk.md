# Elecrow solder mask, silkscreen and edge fixes (Rev 2.1, both boards)

Date: 2026-12-20. Rules: [[decisions/2026-12-20-elecrow-fabrication]]. KiCad 10.0.9. No routing, netlist or schematic change. Backups: `PCB/.work/elecrow/` (git-ignored). DRC: `PCB/reports/drc/MiniSumo_TA6586_elecrow.drc.json`, `MiniSumo_DRV8874_elecrow.drc.json` (with `--schematic-parity`, `--refill-zones`).

All mask numbers are **unverified against Elecrow CAM**. They are computed geometry and a KiCad overlap test, not an Elecrow confirmation.

## DRC counts (before / after)

| Item | TA6586 before | TA6586 after | DRV8874 before | DRV8874 after |
| --- | ---: | ---: | ---: | ---: |
| copper_edge_clearance (error) | 1 | 0 | 1 | 0 |
| text_height | 7 | 0 | 7 | 0 |
| text_thickness | 28 | 0 | 28 | 0 |
| silk_overlap | 41 | 0 | 35 | 0 |
| silk_over_copper | 37 | 0 | 32 | 0 |
| silk_edge_clearance | 2 | 0 | 2 | 0 |
| lib_footprint_mismatch | 6 | 9 | 6 | 9 |
| schematic parity issues | 0 | 0 | 0 | 0 |
| unconnected (unrouted) | 188 | 188 | 196 | 196 |

lib_footprint_mismatch +3 (R4, U15, U13): the board copy now differs from the stock/library footprint (silk edits, U13 move). Expected.

## 1. Solder mask web

Web = pad gap + 2 x |negative margin|. Margin is set per pad (`solder_mask_margin`); thermal pad (17) and its separate 2.46 x 3.55 mask opening are unchanged. Project footprints changed in `PCB/MiniSumo_Motor.pretty` (VSSOP-10 and HTSSOP-16 PWP0016J) and on the boards; U17 is a board-level override only (stock footprint).

| Part | Pad (mm) | Gap | Margin before | Margin after | Opening (mm) | Web after |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| U19 INA237 VSSOP-10 | 1.45 x 0.30 | 0.20 | 0 | -0.03 | 1.39 x 0.24 | 0.26 |
| U6, U7 DRV8874 HTSSOP-16 | 1.50 x 0.45 | 0.20 | +0.05 (web 0.10) | -0.03 | 1.44 x 0.39 | 0.26 |
| U17 SN74LV4T125 TSSOP-14 | 1.55 x 0.40 | 0.25 | 0 | -0.02 | 1.51 x 0.36 | 0.29 |

Openings are 0.06 mm (0.04 for U17) narrower than the pads, so mask covers 0.03 mm (0.02) of each pad edge. I used -0.03 instead of -0.025 to keep float margin.

Check: KiCad has no minimum-web rule, so on a temp copy I added +0.125 mm to those pad margins and ran DRC. 0 `solder_mask_bridge` means every web >= 0.25 mm. Adding +0.135 instead flagged only U19, U6, U7 (web 0.26 < 0.27) and not U17 (0.29), as computed. The real boards have 0 solder_mask_bridge. Not a CAM result.

Open: the 0.24 mm opening on 0.30 mm INA237 pads leaves 0.03 mm of mask on each pad edge. Elecrow's mask registration (not stated in the PDF) could eat into it. Ask Elecrow whether they accept it.

## 2. Silkscreen

- All silk strokes < 0.15 mm raised to 0.15 (232 on TA6586, 227 on DRV8874, including stock footprints on the board) and the six project footprints in the library. Board JOLTIK artwork polygons (width 0, filled) untouched.
- Text: visible silk text raised to >= 0.8 mm height and >= 0.15 mm thickness (U15 and U13 footprint text, M1/M2/BAT).
- Brand font (owner request): the 31 board-level silk labels (pin labels, M1, M2, BAT, JOLTIK, JOLTIK HEART, Design by) now use face `a_Simpler`, bold where set. Rev 2 labels originally used `a_Simpler Bold` (31 gr_text items in Rev 2 pcb). Footprint reference text stays on the KiCad stroke font. The TTF failed KiCad's stroke-weight check at 0.8 mm. Sizes that pass: pin labels and M1/M2/BAT/Design by at 1.0 mm, JOLTIK and JOLTIK HEART at 1.5 mm (were 0.95 / 0.85, passed neither at 1.0 nor 1.2). DRC passes with the TTF; I did not look at a rendered image. The text is drawn as outlines, so the owner should check how it prints. JOLTIK and JOLTIK HEART text grew; owner decides if 1.5 mm is acceptable.
- Reference texts moved (free spot search, same layer, no overlap with silk/pads): TA6586 C32 C33 C35 C36 C38 JP1 KEY1 KEY3 L1 R1 R3 R9 U18 U19 U24 and C11 C13 R4 (to centre); DRV8874 C32 C33 C35 C36 C38 L1 R1 R3 R6 R9 U18 U19 and C11 R4. No reference was hidden. M1, M2, BAT and Design by were moved to free space.
- Silk segments deleted (16 per board) because they crossed pads or other silk: mostly the DP0 OLED outline (the OLED footprint outline crosses U18/U19/C35/C37 pads, so the module box is partly gone), a duplicate edge of 3.3V_SEN next to 5V_SEN, one R4 line, U15 outline lines (one hung over the board edge, U15 pin-number text conflict), U13 line. U15 pin label `13` shifted 0.3 mm on TA6586.
- The OLED silk outline over U18/U19 also shows the OLED display body sits over the buck/INA area. That is a placement matter, not changed here.

## 3. U13

U13 pad 1 was 0.6585 mm from the outline. U13 moved +0.05 mm in X on both boards (111.43 to 111.48; pad edge to outline now 0.7085 mm). No courtyard or clearance DRC errors after the move. copper_edge_clearance is 0 on both.

## What remains

- 0 text, silk and mask-bridge warnings. Only lib_footprint_mismatch 9 (warning) and the unrouted connections.
- Not covered: XT30U library vs board mismatch (M2 of the cross-check), unrouted copper, Elecrow CAM.

## Unverified

- Mask web (see above), TTF silk print quality at 0.15 mm stroke, Elecrow acceptance of 0.15 mm stroke and 0.8 mm height as printed numbers (from the PDF only).
- Output copper-to-edge 0.7 mm measured by KiCad from pad edge to the outline line centre.
