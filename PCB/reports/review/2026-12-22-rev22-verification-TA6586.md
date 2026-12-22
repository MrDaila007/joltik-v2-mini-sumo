# Rev 2.2 TA6586: independent verification

22 December 2026. Board at HEAD (`3ed068b`, branch `rev2.2`) compared with tag `rev2.1-order`. Board, schematic and project files were not edited (md5 checked). Scratch and scripts: `PCB/.work/verify_rev22_TA6586/`.

## Verdict

**Layout passes: no design blocker found.** The order is **not ready to send**: B1 is open. A clean DRC does not prove the circuit works, and nothing was measured on hardware.

## Blockers (release, not layout)

**B1. Manufacturing data is Rev 2.1.** `PCB/fab/` (Gerbers, zips, BOM, CPL, `.work/split_TA6586` dump) and `PCB/panel/` were not regenerated after the layout. Ordering from them builds the old board. Regenerate, then verify the exported files.

## Should fix

**S1. Bottom side is hand-soldered, but most of its references are hidden.** Hidden on B.Cu: C9, C10, C14-C18, C26-C29, Q1, R16, R18-R24 (also hidden in Rev 2.1, when fewer of these were owner work by plan). Parts look alike: R22 (10k, at 136.9, 105.6) sits beside R23 (100k, 134.7, 105.6). C14, R9, R10 are DNP. Provide a bottom assembly drawing with references, values and DNP marks, or show the references.

**S2. Silk lines 0.12 mm, below the 0.15 mm fab rule:** KEY1 (8 lines), KEY3 (8), C31 (2), R2 (2), R8 (2). New with the Rev 2.2 footprints; Rev 2.1 had none. DRC does not check this. The fabricator may drop or thicken them; not an electrical risk.

**S3. CPL rotation for the ICs that are now on top** (U16, U17, U20-U23) is untested. `make_assembly_split.py` offsets are SOT-23 +180, TSSOP +270. Check pin 1 of every IC in the JLCPCB placement preview.

**S4. `PCB/docs/fabrication-rules.md` still says white mask.** The owner decided green (required for Economic). Update it so the order form does not follow the old line.

## Notes

- **N1. New via-in-pad** on test points TP6 (134.1, 109.4), TP8 (137.0, 113.8, hole at pad edge), TP9 (123.5, 87.2). Rev 2.1 had none; the layout report does not mention it. Bottom hand side, test pads only: solder may wick through.
- **N2. Teardrops depend on the export method.** Stored zone fills match a `ZONE_FILLER` refill (0 of 190 zones differ by more than 0.01 mm2). `kicad-cli --check-zones`, used by `export_fab.sh`, regenerates teardrops and produces more of them than are stored (F.Cu 136 vs 186 Gerber regions, B.Cu 114 vs 139). Rev 2.1 behaves the same way. DRC is 0 errors both with and without refill. Inspect the exported Gerbers, not only the editor view. The stored board has 168 teardrop zones.
- **N3. Driver 5 V inputs run close to motor copper:** AIN_L_5V 0.21 mm, AIN_R_5V 0.26 mm (12.5 mm of B.Cu within 1 mm of U6_7), BIN_R_5V 0.32 mm. Same as Rev 2.1. BIN_L_5V improved from 0.26 to 0.94 mm. No sensor, I2C or MCU logic net is within 1.0 mm of U6_5/U6_7/U7_5/U7_7 copper.
- **N4. VBAT (ADC) route** 23.4 mm to 43.9 mm, 3 vias, now mostly B.Cu; 7 mm of it over the BAT_SYS pour on In2. No parallel run beside motor or SW_BUCK copper. C31 (100 nF) stays at the U24 end, about 40 mm of track from the ADC pin. Check ADC noise with motors running. LINE_R B.Cu over BAT_SYS grew from 0.5 to 3.9 mm.
- **N5. +5V.** All four sensor header pins are fed without using any 0.4 mm segment; path lengths are unchanged (50 to 73 mm). The 0.4 mm segments feed U17 pin 14, the JP2/TP7 branch and the JP1 stub. Paths to U17 (53 to 76 mm) and JP2 (83 to 112 mm) are longer. By estimate (IPC-2221, 1 oz outer, 10 C rise) 0.4 mm is enough for 1 A; the load was not measured.
- **N6. Decoupling** (cap supply pad to IC pin, track length, one via): U16 2.7, U17 2.4, U20 2.4, U21 2.3, U22 6.4, U23 2.0 mm. All better than Rev 2.1 (U16 11.5, U17 13.6, U20 7.3, U22 21.9, U23 45.5) except U21, unchanged in practice (2.4). GND side relies on the pour and vias; the nearest GND via is up to 3.3 mm from the pad (C18 cap side, U22 pin side).
- **N7. Module clearance.** No top SMD is inside the RP2040-Zero area. U16 and U23 bodies are about 0.4 mm below the estimated module edge (18 mm wide module centred on its pin rows). Check by dry fit.
- **N8. Silk.** Two silk-on-silk warnings (DP0 outline with U22; DP0 `D C + -` text with C13 outline). The DP0 labels will be partly covered by C11. U19 has no pin-1 triangle (not moved in this revision). Pin-1 triangles of U16-U18 and U20-U24 sit at pad 1. No silk-on-pad DRC finding. "2S ONLY" is inside the outline (B.SilkS, y 117.6-118.8, edge 120.48).
- **N9. Height.** U22 sits at the left edge of the OLED outline; it is SOT-23-5. C11/C13 positions are unchanged from Rev 2.1. No 3D or enclosure check was done.

## Evidence

| Check | Result |
| --- | --- |
| ERC, `--severity-all` | 0 violations |
| DRC, `--severity-all --schematic-parity --all-track-errors --refill-zones` | 0 errors, 0 unconnected, 0 parity; 11 warnings (9 `lib_footprint_mismatch`, 2 `silk_overlap`) |
| Pad-to-net map, Rev 2.1 vs HEAD | identical |
| Minimum track / vias | 0.2 mm; 157 of 0.7/0.3 and 58 of 0.8/0.4 |
| PTH annular ring >= 0.2, hole-to-hole >= 0.45 | pass |
| Copper to edge 0.7 mm | pass (project DRC rule) |
| Mask web >= 0.25 mm between pads of a footprint | pass |
| Silk text >= 1.0 / 0.15 mm | pass; silk lines fail, see S2 |
| SMD on B.Cu | only C, R, Q1 (C14, R9, R10 DNP), plus test pads and jumpers |
| SMD ICs U16-U24 | all on F.Cu; U6/U7 are DIP-8 through-hole |
| C11, C13 | `Assembly=HAND` |

**Copper unchanged** (identical tracks and vias): U6_5, U6_7, U7_5, U7_7, BAT_IN, SW_BUCK, BST_BUCK, INA_INP, INA_INN, VBAT_RAW, MCU_5V, MOTOR_ARM_B, LINE_L, SCL, RX, TX, TSOP_VS, FC_VSEL.

**Copper changed:** +5V, 3.3V, GND, BAT_SYS (1 segment out, 3 in, same widths), AIN_L, AIN_R, BIN_L, BIN_R and their `_5V` nets, IR, KEY0, LINE_R, MOTOR_EN, MOTOR_OE_N, Net_R16_2, SDA, START, SEN_FC, SEN_FL, SEN_FR, SEN_L, SEN_R and their `_OUT` nets, VBAT.

**Motor zones:** outlines unchanged; fills changed slightly (U6_7 +3.6 mm2 B, +4.5 mm2 F; U6_5 -1.0; U7_5 -0.5). Motor tracks identical. BAT_SYS In2 pour 920.3 to 919.1 mm2.

**Moved footprints:** C17, C18, C26-C29, U16, U17, U20-U23. KEY1, KEY3, R4, buck parts and Kelvin taps did not move.

## Not checked

Datasheet PDFs (pinout relies on the unchanged pad-to-net map from the verified Rev 2.1; KEY land pattern relies on the schematic-stage note), current or thermal simulation, EMC, 3D fit, the DRV8874 board, live JLCPCB rules or quote.
