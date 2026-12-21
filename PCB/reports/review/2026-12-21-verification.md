# Independent verification, Rev 2.1 TA6586 + DRV8874 + panel

21 December 2026. Reviewer: Verification Engineer (read-only; no board, schematic or panel file was edited). KiCad 10.0.9 via `tools/bin/kicad-cli`. Raw outputs and the helper scripts I used are in `reports/review/raw-2026-12-21/` (ERC/DRC JSON, `inspect*.py`, `panel_edge.svg/png`).
Labels: **[M]** measured from file or tool output, **[C]** calculated from measured values, **[U]** unverified.
A clean DRC/ERC is not proof the circuit works. No bench or SPICE result was reviewed.

## Commands run

- `kicad-cli sch erc --severity-all` on both schematics.
- `kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones`, run in place on both boards.
- Same DRC without parity on `panel/MiniSumo_panel.kicad_pcb`, and a second panel run on a copy with the strict `docs/fabrication-rules.md` values (hole-to-hole 0.45, via 0.7, text 1.0).
- Own pcbnew scripts: track/via/hole inventory, mask web between pads, panel outline and tooling, hidden references, pad nets vs datasheet pinouts.

## Raw results [M]

| Item | TA6586 | DRV8874 | Panel |
| --- | --- | --- | --- |
| ERC | 0 violations | 0 violations | n/a |
| DRC errors | 0 | 0 | 0 (strict rerun also 0) |
| Unconnected | 0 | 0 | 0 |
| Schematic parity | 0 | 0 | not run |
| Warnings | 9 `lib_footprint_mismatch` | 9 `lib_footprint_mismatch` | 38 `lib_footprint_issues`, 2 `lib_footprint_mismatch`, 3 `silk_overlap`, 4 `silk_over_copper`, 1 `silk_edge_clearance` |
| Ignored checks | `missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries`, `footprint_filters_mismatch`, `footprint_type_mismatch` | same | same |

Note [M]: `missing_courtyard` is ignored in every project, so courtyard overlaps and missing courtyards are not checked by any DRC run here. No courtyard review was done [U].

## Fabricator rule check (docs/fabrication-rules.md)

| Rule | Result | Basis |
| --- | --- | --- |
| 4 layers | pass, both boards and panel | [M] `GetCopperLayerCount` = 4 |
| Track >= 0.15, default 0.2 | pass | [M] min track 0.15 mm (2 segments on DRV8874); DRC min_track_width 0.15, 0 errors |
| Clearance >= 0.15 | pass | [M] DRC min_clearance 0.15, 0 errors |
| Via 0.7/0.3, power 0.8/0.4 | pass | [M] only (0.7,0.3) and (0.8,0.4) vias exist; annular 0.2 mm [C] |
| Annular ring >= 0.2 | pass | [M] DRC min_via_annular_width 0.2, 0 errors. PTH pad rings not separately computed [U] |
| Hole to hole >= 0.45 | pass | [M] board projects set 0.45; panel project sets 0.35, but the strict rerun at 0.45 has 0 violations |
| Copper to edge >= 0.7 | pass | [M] DRC min_copper_edge_clearance 0.7, 0 errors |
| Mask bridge >= 0.25 | pass | [C] my script: smallest web between different-net SMD pads is 0.26 mm (U19 INA237 pads, U6/U7 DRV8874 pads, gap 0.20 minus negative mask margin); next 0.29 (U17), 0.30 (JP1). 0 pairs below 0.25. KiCad's own `solder_mask_bridge` check does not enforce a minimum web, so this is my calculation, not a DRC result |
| Elecrow acceptance of 0.24 mm narrowed openings | open | [U] already listed as unverified in the rules doc |
| Silk text >= 1.0 mm / 0.15 mm | pass on boards | [M] board DRC min_text_height 1.0, thickness 0.15, 0 text errors. Panel project allows 0.8 but text comes from the boards |
| Silk vs pad 0.15 | not enforced | [M] `min_silk_clearance` is 0.0 in every project, so pad-to-silk is never checked. Silk over pads is handled by the fabricator trimming it [U] |
| Fiducials 1 mm | pass | [M] 3 fiducials, 1.0 mm pads, on rails at (20.0,-1.5), (60.0,-1.5), (40.0,79.6); 3.5 mm from the panel edge |
| Tooling 2 mm, 5 mm rail | pass | [M] 4 NPTH 2.0 mm at 2.5 mm from the corners; rails 5 mm |
| Panel <= 100 x 100 | pass | [M] about 80.1 x 88.2 mm |
| Mouse bites 0.6 mm holes, tabs >= 4 mm, gap >= 1.6 | **FAIL, see B1** | [M] the gap is 2.0 mm but there are no tabs and no bite holes |

## Findings

### Blocking (panel)

**B1. The panel has no tabs and no mouse bites; the two boards are not connected to each other.** [M]
- Edge.Cuts between the boards (y 38.05 to 40.05): only the two horizontal board edges and their corner arcs; no vertical edge segments across the gap [M, `inspect5.py`].
- No 0.6 mm holes exist anywhere; hole sizes in the panel are 0.8, 0.89, 0.91, 0.95, 1.0, 1.02, 2.0, 2.5, 3.0 mm only [M, `inspect2.py`]. `rg mouse|bite` finds nothing.
- Top board edge is fused to the top rail along its straight length (x 3.0 to 77.0, y 0); the bottom board to the bottom rail (y 78.1). There are no side rails.
- Result [C]: the panel is two separate pieces (top rail + board A, bottom rail + board B). A fabricator would receive two loose parts, and the "5 mm rails with mouse bites" described in `docs/fabrication-rules.md` and in `panelize.py` is not what the file contains.
- Probable cause [C]: `buildTabsFromAnnotations` and `makeMouseBites` produced nothing usable, or `scripts/panel_fix_outline.py` (hardcoded 78.104 and 74.0 mm lengths, stub constants 3.0223 / 2.9999) deleted the tab edges when it "dropped duplicated edges". I did not run the script [U].
- Also unresolved: how the rail is separated from the board edge along the 74 mm fused straight [U]. There is no V-score definition or routed slot.
- Action: Layout/Manufacturing must regenerate the panel with real tabs (or V-score) and re-verify with an Edge.Cuts check. Do not send the panel as is. The individual boards are unaffected.
- If bites are added: hole-to-hole 0.45 mm applies. "0.6 mm holes at 0.4 mm spacing" is only valid if "spacing" means the web between holes (0.6 + 0.4 = 1.0 mm pitch). In KiKit `makeMouseBites` the spacing argument is the center-to-center pitch [U, KiKit docs not in repo]; at 0.4 mm pitch the holes would overlap. Check this when regenerating.

### Should fix (not blocking for the individual boards)

**S1. Panel project settings are looser than the fabrication rules.** [M] `panel/MiniSumo_panel.kicad_pro`: hole-to-hole 0.35, via 0.55, text 0.8, Default class via 0.6. The strict rerun is clean today, but the panel DRC would not catch a violation of the rules doc after regeneration. Set the panel values equal to the boards.

**S2. `panel/~MiniSumo_panel.kicad_pro.lck` exists.** [M] A KiCad editor may have the panel open, or the lock is stale. Check before regenerating.

**S3. Hidden reference designators.** [M] The three-digit panel refs are the cause of all panel silk warnings (see triage); the boards themselves have no silk warnings.

**S4. Footprint libraries.** [M] Imported parts (U13 HC-06, U15 RP2040-Zero, XT30U, OLED, headers, TSOP) come from `BackupProjects_...import-fps` and differ from the library copy. [U] I did not diff the footprint contents against the library or against datasheets for these parts (the datasheets for HC-06 and RP2040 are in `docs/datasheets`, not compared). R4 is the INA237 shunt (2 mOhm, R_2512) and also reports a mismatch with `Resistor_SMD`. Diff R4 specifically: shunt pad geometry and Kelvin connection matter more than any other part here.

### Warning triage, panel (panel coordinates, mm)

| # | Type | Position | Parts | Verdict |
| --- | --- | --- | --- | --- |
| 1 | `silk_edge_clearance` | (78.94, 55.35) | R105 reference vs board edge at x 80.02 | Cosmetic. Silk text may be cut at the edge. Should fix by moving the ref text; not blocking |
| 2 | `silk_overlap` | (75.23, 45.24) | C136 outline vs L101 reference | Ignorable, legibility only |
| 3 | `silk_overlap` | (14.94, 60.55) | U124 reference vs its own B.Silk outline | Ignorable |
| 4 | `silk_overlap` | (5.14, 58.68), (7.52, 56.53) | R110 and R103 references | Ignorable, legibility only; fix with 1 and 2 if the refs are moved |
| 5 | `silk_over_copper` | (74.34, 60.55) | R106 ref over R104 pad 2 (BAT_SYS) | Ignorable: fabricator removes silk over exposed copper. Ref will be partly lost |
| 6 | `silk_over_copper` | (74.94, 43.75) | L101 ref over C136 pad 1 (+5V) | Ignorable, same reason |
| 7 | `silk_over_copper` | (78.94, 55.35) | R105 ref over R105 pad 1 and C135 pad 2 | Ignorable, same reason |
| 8 | `lib_footprint_issues` x38 | all footprints incl. U13, L1 | panel has no footprint library table | Ignorable (panel is generated; boards carry the footprints) |
| 9 | `lib_footprint_mismatch` x2 | R4 (70.44, 23.1), R104 (70.44, 63.15) | R_2512 vs `Resistor_SMD` | Same as board warning; see S4 |
| 10 | board `lib_footprint_mismatch` x9 each | TSOP (121.45,116.3), 3.3V_SEN (159.06,84.79), 5V_SEN (132.26,84.79), R4 (176.5,105.4), DP0 (139.24,100.41), START_MODULE (173.53,84.67), XT30U (173.95,110.0), U15 (108.89,89.75), U13 (111.48,116.16) | Imported and edited footprints | Ignorable for fabrication; S4 for the diff |

None of the silk items affect copper, mask or function. The three-digit ref text is only informative on the assembly drawing.

## Schematic to PCB match

- [M] DRC parity: 0 issues on both boards (footprints, values, nets match the schematics at the time of the run).
- [M] Pin-to-net spot checks against datasheets in `docs/datasheets`:
  - TA6586 board U6/U7 (DIP-8): pin 1 BI, 2 FI, 3 GND, 4 Vcc (BAT_SYS), 5/6 and 7/8 outputs paired, matches the TA6586 pin table. Vcc rating 15 V and 9 A absolute max are datasheet statements [M]; whether 2S/3S battery plus margin stays below 15 V is not reviewed [U].
  - DRV8874 U6: pin 3 nSLEEP (MOTOR_EN), 4 nFAULT, 5 VREF, 6 IPROPI, 8/10 OUT, 11 VM, 12 VCP, 13/14 CPH/CPL, 15 GND, 16 PMODE (3.3 V), pin 7 IMODE (GND), pin 17 EP (GND) match the DRV8874 pin table. The mode meaning of PMODE high and IMODE low was not verified [U].
  - U19 INA237 as VSSOP-10 DGS, 10 pads; U18 AP63205 as TSOT-23-6 matches the datasheet package name; pin by pin footprint dimensions vs datasheet land pattern [U].
- [U] Not compared: all other footprint dimensions vs datasheets (XT30U, JST, buttons, inductor, 470 uF can, HC-06 module, RP2040-Zero), part values against calculations (AP63205 divider and inductor, INA237 shunt scaling, DRV8874 current limit resistor), copper current capacity (`pcb-current-check`), SPICE.

## BOM gaps

- [M] **C14** (470 uF 25 V, Panasonic EEE-FK1E471P, CP_Elec_10x10.5, bottom side, reference hidden on both boards): `LCSC` field is empty, unlike C13 (KNSCHA FZ470UF25V90RV0113, C3445246). It is a parallel second bulk capacitor from a different maker; the part is not orderable from LCSC through the BOM and the footprint is not checked against the Panasonic FK datasheet in `docs/datasheets` [U]. Decision needed: assign an LCSC part, hand-fit, or drop it.
- [M] **R5, R6 (10R, UNI-ROYAL 0603WAF100JT5E, C22859) and C38 (100 nF 50 V, YAGEO CC0603KRX7R9BB104, C14663)** have MPN, manufacturer and LCSC filled on both boards. Reference visibility differs: TA6586 hides all three refs (top silk); DRV8874 shows them. Not a fab problem, but this is where the "hidden refs" gap sits: they will not appear on the assembly silk on TA6586.
- [M] Many parts have hidden references on bottom silk on both boards (C10, C16, C27, C29, R16, R20 to R24, U16, U20 to U23, TP1 to TP9, Q1 and others). No assembly drawing can identify them from silk. Acceptable if assembly data comes from CPL/BOM only.
- [M] Reference gaps in numbering (C1 to C8, R7, R11 to R15, XT1 to XT29 etc.) are consistent with a Rev 1 to Rev 2.1 rewrite; not an error.
- [U] I did not regenerate a BOM or CPL; no JLCPCB/Elecrow stock or price check.

## Verdict per board

### TA6586 board
- Blocking: none found in the board file itself. [M] ERC 0, DRC 0 errors, 0 unrouted, parity 0, rules-doc geometry met.
- Accepted risks [U]: two DIP-8 TA6586 parts hand-soldered; C14 sourcing; footprint diffs (S4); courtyards unchecked; electrical sizing and thermal not reviewed; Elecrow 0.24 mm mask openings and white mask fine-pitch behaviour.

### DRV8874 board
- Blocking: none found in the board file itself. [M] same results. Last route round used a single 0.15 mm stub for U19 pin 8 (BAT_IN) and 0.15 mm is the minimum track, so this has no margin [M, from the routing report].
- Accepted risks [U]: INA237 sense routing quality (INP/INN length mismatch 1.1 mm, from the routing report [C]), thermal vias in the HTSSOP pads (tenting not decided), C14 sourcing, footprint diffs, current capacity of the 2 A buck and motor copper on 1 oz outer layers (no calculation reviewed).

### Panel
- **Blocking: B1.** Do not order the panel until tabs/bites (or V-score) exist and the Edge.Cuts are re-measured. Everything else on the panel (rails, tooling, fiducials, size, DRC) passes.

## Not checked
Gerber/drill output (`fab/` appeared untracked during my run and was not reviewed), courtyard overlaps, impedance and EMC, thermal, current capacity, footprint dimensions against datasheets other than the pin numbers above, SPICE, firmware pin mapping.
