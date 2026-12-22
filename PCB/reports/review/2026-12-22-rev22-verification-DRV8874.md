# Rev 2.2 DRV8874: independent verification

22 December 2026. Board at HEAD (`3961111`, branch `rev2.2`) compared with tag `rev2.1-order`. Board, schematic and project files were not edited (md5 checked). Scratch and scripts: `PCB/.work/verify_rev22_DRV8874/`.

## Verdict

**Layout passes: no design blocker found.** The order is **not ready to send**: B1 is open. A clean DRC does not prove the circuit works; nothing was measured on hardware.

## Blockers (release, not layout)

**B1. Manufacturing data predates this layout.** Last commit touching `PCB/fab` / `PCB/panel` is `9c4d961`, before `3961111`. Regenerate Gerbers, drill, BOM, CPL and panel, then check the exported files.

## Should fix

**S1. Owner hand-solders the bottom, but almost all bottom references are hidden.** Hidden on B.Cu: C9, C10, C14-C17, C22, C26-C29, C31, R3, R9, R10, R16, R20-R23, TP1-TP9. Visible: R1, C37, C39, D1, JP1, JP2, TP10. The hand list also mixes 0805 100 nF (C9, C10, C15-C17, C22, C26-C29, C31) with 0603 100 nF (C37, C39). Provide a bottom assembly drawing with reference, value, package and DNP (C14, R9, R10).

**S2. Check rotations in the JLCPCB placement preview.** Trial CPL built from HEAD: U16/U22/U23 180, U20 0, U21 90, U24 90, U18 270, U19 270, KEY1/KEY3 270 (the new TS-1187A footprint has no offset rule, never previewed).

**S3. DRV8876 stand-in conflicts with the factory BOM.** The BOM places 2.2k on R18/R19 (C4190), correct for DRV8874. The documented stand-in (DRV8876 with 1.0k) needs R18/R19 reworked by hand. Decide before ordering.

## Notes

- **N1. C27/U21 decoupling got slightly worse.** U21 moved to the top, C27 did not: 3.3 V track 2.4 -> 3.8 mm, GND pads 6.3 mm apart (joined by vias/planes). Acceptable for a 74LVC1G17 buffering slow sensor signals. The other five are much better than Rev 2.1 (track 1.9-2.3 mm; C39/U24 was 28.8 mm).
- **N2. Teardrops.** Stored: 167 -> 85. 82 old teardrop sites are gone, all on rerouted nets (BIN_L 10, GND 9, SCL 7, Net_R16_2 6, 3.3V 6, others fewer; BAT_IN 2 on the divider branch). None lost on +5V, BAT_SYS, INA, motor or buck nets. `export_fab.sh` uses `--check-zones`, which regenerates teardrops (Gerber regions F.Cu 84 -> 103, B.Cu 40 -> 61), so the fab files will differ from the editor view. DRC is clean with and without refill. Look at the exported Gerbers.
- **N3. GND stitching vias.** Removed: (120.5,114.5), (123.0,113.3), (126.5,102.5), (128.2,109.7), (135.9,94.7), (137.0,90.6). All are more than 17 mm from U6, each has a new GND via within 1.3-3.9 mm. GND vias within 6 mm of U6 (9) and U7 (11) are unchanged. F.Cu GND pour is now 29 pieces (was 19), area 1166 -> 1282 mm2, no isolated-copper finding; In1 ground stays one piece.
- **N4. Longer logic nets.** BIN_R 54.8 -> 114.5 mm, VBAT 17.2 -> 39.7 mm, SEN_R 13.5 -> 38.2 mm. BIN_R and VBAT stay more than 1.0 mm from motor, switch-node and charge-pump copper on their own layer. C31 stays at (120,97), away from the ADC pin's direct path. Check ADC noise with motors running.
- **N5. Same-layer proximity below 1 mm.** I_MOTOR_R to M_R_1 0.25 mm (about 8 mm of run) and MOTOR_VREF to CPL_L 0.33 mm: both copper unchanged from Rev 2.1. I_MOTOR_L 0.9 mm, 3.3V to CPL_L 0.83 mm, MOTOR_FAULT_N 0.99 mm: short.
- **N6. BAT_IN branch at 0.2 mm is acceptable.** After the tap it feeds only R1 (39k) / R3 (10k), about 0.26 mA at 12.6 V. The R4-R5 Kelvin tap, U19 VBUS and all high-current BAT_IN copper are identical to Rev 2.1.
- **N7. Module clearance.** Top IC courtyards start at y 107.70 or lower on the board (larger y). A 23.5 x 18 mm RP2040-Zero centred on its pin rows ends at about y 106.4 (dimension from memory, not from a datasheet), so about 1.3 mm margin, and a 2.54 mm header strip ends at about y 106.3. U20/U21 are clear to the right (x >= 134.1). The footprint courtyard (17.3 mm) is narrower than the real module. Dry-fit.
- **N8. Connector bodies.** U13 (HC-06) and TSOP footprints outline only the pins/sensor base. A right-angle or bent module could overhang U16/U22/U24. Check by dry fit.
- **N9. OLED area.** No moved part is inside the DP0 outline (x >= 139.1); U20/U21 end at x 138.3 / 138.9. C11/C13 did not move.
- **N10. R30** moved (123.0,110.7) -> (124.5,113.1). It is the 3.3V -> TSOP_VS filter resistor; TSOP_VS length is unchanged (9.7 -> 9.8 mm).
- **N11. Silk.** Pin-1 marks present on U16, U18, U20-U24, U6, U7 at pad 1. No silk-on-pad or silk-overlap DRC finding. U16, U20-U23 references are hidden (factory placed).
- **N12.** `fab/assembly/lcsc_picks.csv` lacks the Basic/Extended type for the changed lines (script prints 11 "unknown"). Cost estimate only; every placed part has an LCSC code.

## Evidence

| Check | Result |
| --- | --- |
| ERC `--severity-all` | 0 |
| DRC `--severity-all --schematic-parity --all-track-errors`, with `--refill-zones` and on stored fills | 0 errors, 0 unconnected, 0 parity; 9 `lib_footprint_mismatch` warnings |
| Pad-to-net map, Rev 2.1 vs HEAD | identical |
| Stored fills vs ZONE_FILLER refill | 0 of 100 differ by more than 0.01 mm2 |
| Track / vias | min 0.15 mm (two BAT_IN segments at U19, as before), otherwise 0.2; 210 x 0.7/0.3, 59 x 0.8/0.4 |
| Hole-to-hole / PTH ring | min 0.45 / 0.305 mm, pass |
| Copper to edge 0.7 | pass (project DRC rule) |
| Mask web >= 0.25 between pads of a footprint | pass (bounding-box check) |
| Silk text >= 1.0/0.15, lines >= 0.15 | pass |
| New vias in SMD pads | none |
| Side rules | top SMD ICs U16-U24 (U6/U7 marked HAND); bottom only C, R, D1, test pads, jumpers |
| Trial JLCPCB split | 30 SMD, all top; C11/C13, U6/U7 excluded |
| Gerber export `--check-zones` (scratch) | completes without error |

**Copper identical:** +5V, BAT_SYS, BST_BUCK, SW_BUCK, INA_INP, INA_INN, CPH_L/R, CPL_L/R, VCP_L/R, M_L_1/2, M_R_1/2, I_MOTOR_R, LINE_L, MCU_5V, MOTOR_VREF. Motor zone areas unchanged (+0.1 mm2 at most). BAT_SYS In2 pour 978.5 -> 974.1 mm2. The author's list of unchanged critical copper is confirmed.

**Moved:** U16, U20-U24, C17, C26, C28, C29, C39, R30. Footprint change in place: KEY1, KEY3, C19, C21, R2, R8.

## Not checked

Datasheet PDFs (pinout rests on the unchanged pad-to-net map), KEY land pattern against the XKB datasheet, current/thermal/EMC simulation, 3D fit, live JLCPCB rules or quote, Gerber visual review.
