# Morning checklist: owner decisions and unverified items, Rev 2.1

Status: the fab export in this folder is a DRAFT, regenerated 2026-12-21 evening from git HEAD 00de36a (rounds 5 and 6) with zones refilled. Nothing has been ordered. Labels: **[M]** measured from files or tool output, **[U]** unverified, **[D]** owner decision needed.

Sources: `fab/README.md` (open items, fill proof, hidden-reference note), `reports/review/2026-12-21-round5-verification.md`, `reports/review/2026-12-21-round5-power-emc.md`. The older review reports (2026-12-21-verification.md, 2026-12-21-power-emc.md) predate round 4 and are superseded by these.

Current gate [M]: DRC with `--refill-zones` on both boards and the panel is 0 errors, 0 unconnected, 0 parity issues (boards); warnings only (library mismatches). Clean DRC does not prove the boards work. The Gerber fill check (DRV8874 top GND pour, motor zones, teardrops present in F.Cu/B.Cu) passed, numbers in `fab/README.md`.

## A. Decisions for you

1. ~~Surface finish~~ **decided: HASL lead-free** (job file and README updated).
2. **[D] Fabricator:** Elecrow, JLCPCB or PCBWay (all three quote-only; no prices are published). Pick after the answers in section B.
3. ~~DNP confirmation~~ **decided:** D101 (SMBJ15A) is populated (now in the SMD BOM/CPL). R9, R10, R109, R110 stay DNP until the OLED module pull-ups are measured; check at bring-up that each I2C bus has a pull-up somewhere [U].
4. ~~TA6586 board and 3S~~ **decided:** TA6586 stays 2S only; no passive clamp can hold the rail below 15 V. The TA6586 board carries "2S ONLY" in bottom silk (done, commit deb0397). 3S needs an active clamp (schematic change, not done).
5. ~~AP63205 1 oz vs 2 oz~~ **decided:** 1 oz outer / 0.5 oz inner kept, 5 V load limit about 1 A (layout worst case 0.93 A). Measure buck temperature at 0.9 A on the bench.
6. **[D] Panel rails:** the boards stay solidly joined to the top and bottom rails (no bites there). Rails must be removed by hand (cut or saw). Accept, or ask Layout for a break-away along the rails.
7. **[D] Whether to treat any revision as production.** AGENTS.md requires your separate approval; nothing here is a production release.

## B. Questions to ask the fabricators (Elecrow first; the Elecrow question is still unsent)

1. **0.24 mm narrowed mask openings** at fine pitch (U19 INA237, U6/U7 DRV8874, TA6586 ICs): Elecrow's stated minimum mask bridge is 0.25 mm. Verification report (calculated, not a DRC result): smallest web is 0.26 mm. Does Elecrow accept this? [U]
2. **White mask with black silkscreen** at fine pitch (Elecrow silk colour not selectable; JLCPCB silk colours not listed) [U].
3. **0.5 mm NPTH mouse bites**, 1.0 mm pitch, 6 mm tabs: accepted? Minimum NPTH drill? [U]
4. **SMD-only assembly** (THT left unpopulated) accepted? Min quantity; setup, stencil and per-part fees; the Elecrow BOM template (not seen). Elecrow overage rules for 0603-1206 passives (min 50 + 30) were from a summary, unconfirmed [U].
5. **Pad 17 via-in-pad under each DRV8874** (8 vias 0.7/0.3 per driver, 16 per board): can they fill/plug the vias on a 4-layer board, at what cost and lead time? The project rule forbids open via-in-pad. Without an answer, open vias may wick solder from the exposed pad [U].
6. **Two different designs in one panel** (JLCPCB "same stackup"; PCBWay "Different design in panel"; Elecrow not stated) [U].
7. Copper weight order text: "4 layers, 1 oz outer / 0.5 oz inner, Inner1 = 2nd layer, Inner2 = 3rd layer".

## C. Mechanical checks before you order (no model was checked) [U]

1. **[CLOSED by owner, see decision 7]** **XT30U footprint vs the fabricated Rev 1 connector:** the XT30U-M footprint comes from the import library and differs from the library copy (warning lib_footprint_mismatch). Compare against the physical XT30U you already have and the Rev 1 board.
2. **[PARTLY CLOSED: cans/OLED by decision 9; KEY actuators and JP1/JP2 still open]** **Height and clearance:** C11 and C13 are now on the TOP side under the OLED (CP_Elec 10 x 10.5 mm cans, display stack 11 mm measured by the owner, +0.5 mm nominal, tape on the display underside; real can height not measured [U]). C14/C114 are DNP, so the bottom has no tall part. Still check KEY button actuators (HX 3x4x2 SMD) and the JP1/JP2 solder jumpers (bottom, hand-set) against the chassis.
3. **Imported footprints** (U13 HC-06, U15 RP2040-Zero, OLED, headers, TSOP, XT30U) were not compared with their datasheets, and the U13 pad 1 to outline distance is 0.6585 mm against the 0.7 mm rule (from an earlier decision note, not re-measured) [U].
4. Courtyards are not checked anywhere (`missing_courtyard` is ignored in every project) [U].

## D. Bench checks after the boards arrive [U]

1. **Stall current:** DRV8874 limit is about 1.4 to 1.65 A per motor (assumption from Pololu stall extrapolation); TA6586 has no current limit and can see about 3.15 A per motor. Measure the real motor stall current and the supply sag.
2. **DRV8874 OUT2 necks** (`M_L_2`, `M_R_2`, 0.3 mm x 1.7 mm): estimated 25 K rise at 1.5 A and 32 K at 1.65 A (IPC-2221, pessimistic). Measure temperature at stall; widen to 0.45 mm if it is hot and clearance allows. This was a review recommendation and may or may not have been changed in round 4.
3. **TA6586 SDA/SCL near motor copper (round 6 moved SDA/SCL >= 1.8 mm away from motor copper; this check stays as a bench check):** earlier SDA ran 19.5 mm beside U7_7 with a 0.20 mm gap. Scope SDA and SCL with the motors switching; re-route if there are errors.
4. Scope `BAT_SYS` at hot-plug (overshoot with a 1.4 mF bulk and an assumed harness inductance; about 16 % at 3 uH, calculated).
5. Buck: 5 V ripple and temperature at 0.9 A and at the worst case.
6. DRV8874 driver temperature (RthJA of the real board unknown; 16 plain vias in the pad).
7. First power-up per `docs/test-plan/` before connecting motors.

## E. Parts and files

1. **LCSC gaps:** all 104 SMD parts have an LCSC code (owner picks, `fab/assembly/lcsc_picks.md`); 14 hand-solder parts (headers, OLED, HC-06, RP2040-Zero, XT30U-M) still have none (the 4 motor wire pads need none) (`fab/assembly/panel_missing_LCSC.csv`). Do not guess LCSC numbers for them. BOM MPN columns for SN74LVC1G17 still name the original part, not the substitute (C14/C114 are DNP and not in the BOM).
2. **CPL rotation:** the JLCPCB CPL has the rotation table and bottom formula (third-party rules, unverified); PCBWay/Elecrow are raw. 104 SMD parts, 51 top / 53 bottom. Check every IC, the four top electrolytics C11/C13/C111/C113 (rotation 270) and the polarised parts in the fabricator's placement preview (`fab/assembly/CPL_rotation_audit.md`).
3. Gerbers were rendered with a Python library only (see `fab/README.md`), never in a fabricator viewer or CAM. Open them in the fabricator's online viewer before paying.
4. Hand-solder: 24 rows (modules, headers, DIP-8 TA6586, XT30U, TSOP, OLED, 4 motor wire pads, U106/U107), list in `fab/assembly/panel_handsolder_THT.csv`. The README has a hidden-reference table (DRV8874 R3, R5, R6, R9, R10, M1/M2 and TSOP positions) for the hand assembly.
5. Panel size is now 80.02 x 88.10 mm in `docs/review/rev21-fabrication-cost.md` (was 90.02). Re-quote with this size. Panel project settings are looser than the board rules (hole-to-hole 0.35, text 0.8): the strict rerun was clean, but fix for future regenerations.
6. Silk: the panel DRC now shows no silk warnings (44 warnings, all library related) [M]; many reference texts are hidden by design (62 on DRV8874, 56 on TA6586), so use the README table for hand assembly. Fab removes silk over copper.
7. Independent review of the export itself does not exist; the Verification role has not seen these Gerbers.

## Decisions made with the owner (2026-12-21, step by step)

1. **D1 (SMBJ15A) on DRV8874:** populated, DNP removed (commit 27a3bcb). BOM/CPL re-exported: D101 is in the SMD set (108 parts at that time; 104 now, see decision 10).
2. **R9/R10 (R109/R110) I2C pull-ups:** stay DNP until the OLED module pull-ups are measured.
3. **TA6586 and 3S:** no TVS can hold the rail under 15 V while not conducting at 13.05 V (TVS clamp is well above stand-off; SMBJ15A ~24 V from memory, no datasheet in repo). The board stays 2S only; 3S needs an active clamp (schematic change, not done).
4. **Finish:** HASL lead-free.
5. **Copper:** 1 oz outer / 0.5 oz inner kept. 5 V load limit ~1 A (layout worst case 0.93 A). 2 oz outer rejected: it needs >= 0.25 mm track/space (fab summary, unverified), not possible at 0.5 mm pitch IC pins. Measure buck temperature at 0.9 A on the bench.
6. **LCSC numbers:** all 62 SMD gaps filled from `fab/assembly/lcsc_picks.csv` (live LCSC/JLCPCB pages, no datasheets read). Owner picks: SN74LVC1G17 = UMW clone C7394021 (TI original out of stock); all six 470 uF caps = C3445246 (same as C11/C13). Q1 uses the exact MPN MMBT3904LT1G (C81464, Extended); the Basic JSCJ C20526 would save one extended-part fee, not decided. 22 nF 0805 (C107147) is Extended. hand-solder parts (headers, OLED, modules, XT30U; 14 now, the JST XH were replaced by wire pads) have no LCSC number by design. Land patterns of the picked parts were not compared with datasheets.
7. **Mechanical, owner-checked (2026-12-21):** OLED plugs in through a socket (or extended 2.54 mm pins), so height over L1/U18 has margin: closed. XT30U footprint: the same connector fitted in many earlier revisions, with play in the socket but no problem; it is soldered to a short wire: closed (footprint still differs from the library copy, not an issue by owner decision). Still open: C11/C13/C14 height vs chassis/battery, KEY1/KEY3 actuator access, JP1/JP2 hand bridging, OLED module I2C pull-ups.
8. **Out-of-stock parts (owner decisions 2026-12-21):** C32/C132 10 uF 50 V 1206 changed from C89632 (0 stock at LCSC) to drop-in C5449000 (CCTC, datasheet not read). DRV8874PWPR (U106/U107) is out of stock at LCSC, JLCPCB, DigiKey and TI (DigiKey backorder: 2027-02-22, 26 weeks): the factory does NOT place them; they are in the hand-solder list, the owner buys 4+ spares and hot-air solders them (exposed-pad HTSSOP-16). (Counts later superseded: 104 SMD parts, see decision 10.) Everything (Gerbers, BOM, CPL, README counts) was regenerated 2026-12-21 evening; BOM/CPL now have 104 SMD parts (see decision 10). Details: `fab/assembly/lcsc_alternatives.md`.
9. **Display height (owner measured 2026-12-21):** 11 mm from the board to the display underside (socket + pin header stack), display underside to be taped with insulating tape. Against the 10.5 mm cans: +0.5 mm nominal (C11/C13 FZ470UF25V90RV0113 max 10.5; EEE-FK1E471P 10.2 +/-0.3). Tight with the opus tolerance estimate (can up to 10.8 mm leaves 0.2 mm): the tape matters. C11/C13 were then moved to the top under the display (round 5, done, see decision 10).
10. **Round 5/6 layout decisions (owner, 2026-12-21), now in the export:** C11/C13 (C111/C113) on the TOP under the display; C14/C114 DNP on both boards (no current limit on TA6586, can does not fit under the display); motor connectors replaced by free wire pads M1/M2 (1.3 mm holes, 2.4 mm pads, 5 mm pitch, for a thin wire up to 0.5 mm2 or a BT2.0/XT30 on a short lead), hand-soldered, not in the factory BOM/CPL; wider motor and power copper, teardrops. The factory SMD set is 104 parts (51 top, 53 bottom); DNP 6; hand 24.

## Final status (2026-12-21 night, from reports/review/2026-12-21-final2-verification.md)

- Independent final verification: no design blocker; both boards and the panel pass ERC/DRC (0 errors, 0 unconnected, 0 parity), strict panel rules pass, all 81 sha256 in fab/README.md match, BOM/CPL consistent (104 SMD, 24 hand, 6 DNP). Items marked "no independent review exists" elsewhere in this file are outdated.
- The panel file panel/MiniSumo_panel.kicad_pcb is now committed. The shipped Gerbers come from a work copy (fab/.work/panel6, git-ignored) that adds only the stackup block and the aux origin (0, 83.104).
- Still NOT verified by anyone: fabricator acceptance (0.5 mm bites, 0.24 mm mask openings, white mask, SMD-only assembly, plugging of 16 pad-17 vias), CPL rotation in the fabricator preview, datasheet land patterns of imported footprints and picked parts, bench behaviour.
