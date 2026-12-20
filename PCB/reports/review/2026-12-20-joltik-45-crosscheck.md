# JOLTIK-45 independent cross-check of Rev 2.1 (TA6586 and DRV8874)

Date: 2026-12-20. Reviewer: Verification Engineer. Nothing under `PCB/boards/` was edited. All checks ran on a copy of both boards, the library and the stock KiCad libraries, using KiCad 10.0.9 (`kicad-cli`) and small Python parsers (not saved to the repo). Input md5: TA6586 pcb `4e354a66...`, DRV8874 pcb `8a44e2a0...`.

## Verdict

Footprints resolve, pad names match symbol pins, and pad-to-net parity is clean on both boards. The five new footprints agree with their sources. But the boards are **not ready for fabrication or for a meaningful DRC**: they have placement only. There are zero tracks, vias and zones, and 188 / 196 connections are unrouted. A "0 parity issues, 0 DRC clearance violations" result says nothing about routed copper. Several Elecrow rules are violated by library footprints (U19, U6/U7) or are not enforced by the project rule set.

## Findings by severity

### HIGH

**H1. Boards are unrouted; DRC cleanliness is vacuous.**
Evidence: `chk6.py` on both pcb files prints `vias 0`, `segments 0 zones 0`. `kicad-cli pcb drc` reports `unconnected_items`: TA6586 188, DRV8874 196. Annular ring, track spacing, hole spacing on vias and copper-to-edge could not be verified for routed copper (there is none). Unverified.

**H2. Project design rules are looser than Elecrow, so DRC will not catch Elecrow violations.**
Evidence (`MiniSumo_*.kicad_pro`, `rules`, identical in both): `min_clearance 0.0` (line 143 of the TA6586 file), `min_via_annular_width 0.1` (Elecrow 0.2), `min_hole_to_hole 0.25` (Elecrow 0.35), `min_hole_clearance 0.25`, `min_track_width 0.2`, `solder_mask_to_copper_clearance 0.0`, no solder mask minimum web. `pad_to_mask_clearance 0` in the pcb setup. `solder_mask_bridge` severity is `error`, but with a 0 mm expansion the web equals the pad gap, so it only fires below about 0.0 mm. Set `min_clearance >= 0.15`, annular `>= 0.2`, hole-to-hole `>= 0.35`, and a mask-web rule of 0.25 before routing.

**H3. Solder mask dam below 0.25 mm on fine-pitch ICs (Elecrow IC dam 0.25).**
Computed from library pad geometry (`chk5.py`, copper gap between different pads, 0 mm mask expansion):

| Part | Footprint | Boards | Pad gap | Result |
| --- | --- | --- | --- | --- |
| U19 INA237 | `VSSOP-10_..._DGS0010A` (1.45 x 0.3, pitch 0.5) | both | 0.20 mm | violates; matches the decision note. Footprint follows the TI land example, so it is the TI example that is below Elecrow's dam |
| U6, U7 DRV8874 | `HTSSOP-16-1EP_TI_PWP0016J` (0.45 wide, pitch 0.65) | DRV8874 only | 0.20 mm gap; each pad carries `solder_mask_margin 0.05`, so the mask web is about 0.10 mm | violates, worse than U19. Not listed in the decision note |
| U17 SN74LV4T125 | stock `TSSOP-14_4.4x5mm_P0.65mm` | TA6586 only | 0.25 mm (0.2499 in float math) | at the limit, no margin |

All other used footprints have a gap of 0.35 mm or more (SOT-23-5, TSOT-23-6 0.35; SOT-23 0.53; JP1 0.30). JP1 0.30 mm is an intentional open jumper. Solder bridge risk at U19 and U6/U7 is unverified; Elecrow may merge mask openings. Decision needed: accept, or get a quote for a finer mask rule.

### MEDIUM

**M1. Silkscreen below Elecrow minimums (height 0.8, line 0.15).**
- DRC `text_height`: 7 per board (`M1`, `M2`, `BAT` board text and `U13` RX/TX/GND/VCC), same on both. Matches the decision note.
- Stroke width below 0.15 mm on silk (`chk` script, lines and arcs): TA6586 296, DRV8874 291 (mostly 0.12 mm, includes all five new footprints and stock footprints). Text thickness 0.1 mm is used on 25 silk text items. Elecrow reads these as below the stated line width; no number is verified beyond the PDF.
- Text sizes below 0.8 mm height appear in the pcb file beyond the 7 DRC hits (e.g. 0.5, 0.6, 0.64, 0.68). I did not determine whether they are hidden or not on silk layers. Unverified.
- Other silk DRC counts (both boards): `silk_overlap` 41 / 35, `silk_over_copper` 37 / 32, `silk_edge_clearance` 2 / 2 (U15 outline).

**M2. XT30U footprint on both boards is a stale, simplified copy and differs from the library footprint.**
Evidence: board footprint `XT30U-M` has 2 pads (3.5 x 3.5 oval, drill 2.5, pitch 5.0). Library `BackupProjects...pretty/XT30U-M.kicad_mod` has 18 pads (9 per net, extra 0.5 mm pads with 0.25 mm drill). DRC `lib_footprint_mismatch` x6 on each board (XT30U, DP0, TSOP, 3.3V_SEN, 5V_SEN, START_MODULE). Schematic points to the library version. If the library version is used, 0.5 mm pads with 0.25 mm drill have 0.125 mm annular ring, below 0.2 mm, and 0.25 mm drills are under the 0.3 mm Elecrow through-hole minimum as printed. The board copy has a 0.5 mm ring and passes. Decide which is authoritative and make the library match the board. XT30U `+` pad mapping: pad 1 is `BAT_IN`, schematic pin `+_1`; the spec PDF only marks the + pole graphically. Physical pad polarity and pitch against the AMASS drawing were not verified.

**M3. C14 is not in the Rev 2.1 BOM delta.**
Both schematics have C14 `EEE-FK1E471P` (Panasonic, no LCSC) on `CP_Elec_10x10.5`, 3 bulk caps. The delta BOM lists only C11/C13 (`C3445246`). The delta BOM says "470 uF D10 x L10.5"; the stock KiCad footprint name matches, but the 10 x 10.5 land pattern against the KNSCHA and Panasonic outlines was not compared with their drawings. Unverified. All three electrolytics are placed on `B.Cu` (`C11` at 156.2, 94.9 on TA6586). Their height (10.5 mm) on the bottom side versus chassis clearance is not checked.

**M4. Many passives have no LCSC number or MPN.**
Both schematics: all 0805 100 nF caps (`C9`, `C10`, `C15`..`C31`), `C30`, R2/R8 0805, R16..R30 0603, TP, connectors, U13, U15, U16, U20..U23, Q1 (TA6586), XT30U, DP0, TSOP has C44620. This blocks BOM validation against footprints for those parts. The delta BOM covers only new and changed parts. All new and changed parts do carry an LCSC number that matches the delta BOM (U18 `C2071056`, U19 `C2864837`, U24 `C128416`, L1 `C54620127`, R4 `C728306`, KEY `C49234124`, R1 `C23153`, R3 `C25804`, R5/R6 `C22859`, R9/R10 `C23162`, C32 `C89632`, C35/C36 `C12891`, C33/34/37/38/39 `C14663`, C11/C13 `C3445246`, D1 `C188412`).

### LOW

**L1. Hole footprints `Hole_gge8301/04/07/10` exist only on the pcb** (4 mounting holes, no schematic part; ring 0 by design, non-plated). Expected, not a parity fault. Check their drill against Elecrow NPTH rules at CAM time.

**L2. `nets.json` has 7 pins per board with no net** (`START_MODULE:4`, `U16:1`, `U19:3`, `U20:1`, `U21:1`, `U22:1`... equals the 7 `unconnected-(...)` nets in the KiCad netlist). Consistent, not a defect.

**L3. JP1/JP2 geometry is not from a datasheet** (known, journaled). JP1 gap 0.30 mm, JP2 gap 0.80 mm. JP1 mask web equals gap (0.30), just above the 0.25 dam. Hand-bridge result untested.

**L4. Hanxia KEY pad geometry is derived from the "mounting reference" (3.4 inner / 5.5 outer / 2.0 height), not a land table** (known). Chassis check of 2.0 mm actuator still open.

## Check results (what passed)

1. **Footprint resolution and pins.** `chk2.py`: TA6586 75 of 75, DRV8874 80 of 80 schematic footprint fields resolve to a real `.kicad_mod` (project lib, `BackupProjects...pretty`, or stock `${KICAD_FOOTPRINT_DIR}`). 29 distinct footprints. For every part, symbol pin numbers and footprint pad numbers agree (no symbol pin without a pad, no named pad without a symbol pin, no netlist pin without a pad). Schematic footprint name equals the pcb footprint name for all 75 / 80 parts.
2. **Parity.** `kicad-cli sch export netlist` (kicadxml) versus pcb pads: TA6586 244 pins, DRV8874 256 pins, 0 net mismatches, 0 pcb pad nets absent from the netlist; only the 4 mounting holes are pcb-only. `kicad-cli pcb drc --schematic-parity`: 0 parity issues on both. `nets.json` matches the netlist pin by pin on both (the 7 unconnected pins are empty). ERC: 0 violations on both (`erc.json`, all severities), but the project ignores `single_global_label`, `four_way_junction`, `simulation_model_issue`, `footprint_filter` (inherited, per the schematic check).
3. **New footprints vs sources.**
   - Hanxia KEY: pads 1.05 x 2.0 at x = +-2.225, inner gap 3.4, outer span 5.5, pad height 2.0 match the maker drawing (viewed page 1). Courtyard +-3.0 x +-1.75 encloses the pads (2.75 edge) and the 4.9 mm tab span. Switch is symmetric, no polarity.
   - L_APV_PNR4020: pads 1.2 x 3.5 at +-1.5 gives a=1.80, b=1.20, c=3.50, matching the PNR4020 row on datasheet p. 2 (viewed). Courtyard +-2.35 x +-2.1 encloses pads (2.1 / 1.75). No polarity. The BOM's "Isat 4.9 A / Irms 3.3 A" are typical values; guaranteed 4.00 / 2.85 (known, previous report).
   - VSSOP-10 DGS0010A: 10 pads 1.45 x 0.3, pitch 0.5, 4.4 mm centre-to-centre equal TI-INA237 p. 43. Pin 1 at left top (y = -1.0), pins 1-5 left, 6-10 right, as the drawing; pin 1 silk mark present. Courtyard +-3.2 x +-1.75 encloses the pads. Pin functions in the netlist match the INA237 pinout (1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+).
   - SolderJumper-2/3 0805: 2 and 3 pads, geometry as described in the footprint note; courtyards enclose pads (JP2 pads to 1.425 vs 1.68, JP3 1.35 vs 1.65). Geometry is a design choice (no datasheet).
   - The new footprints match the library file when placed (differences in the board-vs-library compare are number formatting and bottom-side/rotation only; U19, KEY, JP1 pad coordinates are equal).
4. **Polarity.** C11/C13/C14: pin 1 `+` on `BAT_SYS`, pin 2 on `GND` in both schematics; stock `CP_Elec_10x10.5` pad 1 is `+` and the board pad nets agree (parity pass). DRV8874 D1 `SMBJ15A`: pin 1 `K` on `BAT_SYS`, pin 2 `A` on `GND`; `D_SMB` pad 1 is the cathode. Physical placement orientation (silk polarity marks on the board) was not inspected. IC pin 1 pads agree with the symbols (parity). U18 AP63205 (FB, EN, VIN, GND, SW, BST) and U24 TS5A3167 (NC, COM, GND, IN, VCC) pin mapping follows the delta BOM section; I did not re-read the AP63205/TS5A3167 datasheets.
5. **Elecrow numbers that passed.** Pad gap (trace-to-pad rule uses 0.15): the smallest gap on any footprint is 0.20 mm (U19, U6/U7), above 0.15. Hole-to-hole: 0 pairs below 0.35 mm on both boards. Through-hole pad annular ring: smallest real board value 0.305 mm (RP2040-Zero module pads), header pads 0.343, XT30U board copy 0.5; all >= 0.2. Smallest drill on the boards 0.8 mm (TA6586) / 0.889 mm (DRV8874). No vias exist.
6. **Package vs BOM.** Footprint package agrees with the delta BOM for: R1/R3/R5/R6/R9/R10 0603, R4 2512, C32/C35/C36 1206, C33/34/37/38/39 0603, KEY, L1, U18 TSOT-23-6, U19 VSSOP-10, U24 SOT-23-5, D1 SMB, JP1/JP2 0805 scale. The saved boards now use 0603 for R1/R3 (the earlier 1206 finding is resolved). DNP: schematic `R9`, `R10` (both), `D1` (DRV8874 only); pcb footprints carry `attr dnp` and `exclude_from_bom` for the same parts. The TA6586 3S active clamp and `TL431` are not drawn (known, listed in the schematic check).

## Not checked

Routed copper (none), current capacity, Gerber/CAM, 3D/chassis fit, silk polarity marks, datasheet pinouts of AP63205 and TS5A3167 and TA6586, HTSSOP-16 land against the TI PWP0016J drawing, XT30U drawing, panelisation, assembly (Elecrow PCBA BOM format), the live Elecrow order page.

## Reproduce

`source PCB/scripts/pcb-env.sh`, then on the board copy: `kicad-cli sch export netlist --format kicadxml`, `kicad-cli pcb drc --format json --severity-all --schematic-parity`, `kicad-cli sch erc --format json --severity-all`. The `kicad-cli` in this environment is sandboxed and cannot read `/tmp`; copies must be inside the repo tree.
