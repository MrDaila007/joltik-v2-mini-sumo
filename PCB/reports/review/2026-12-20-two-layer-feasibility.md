# Rev 2.1 on two copper layers: feasibility study

20 December 2026. Study only. `boards/*`, `panel/`, schematics and `.kicad_pro` files were not changed. Everything ran on copies in `PCB/.work/two-layer/` (git-ignored; scripts `prep.py`, `mkdsn.py`, `run_fr.sh`, `imp.py`, `stitch.py`, `metrics.py` are there). Placement is identical to the 4-layer boards. Figures marked "calc" are arithmetic, not measurements. Nothing was fabricated or measured.

## Method

| Step | What was done |
| --- | --- |
| Copy | Placed Rev 2.1 board of each variant, `SetCopperLayerCount(2)` in pcbnew. Parts stay on both sides, so B.Cu carries parts and routing. |
| Rules | Track/space 0.15 min, 0.2 default; via 0.7/0.3; Power class 0.8 mm (0.8/0.4 via). For TA6586 the motor nets `U6_5 U6_7 U7_5 U7_7` were added to Power in the copy, because the project patterns match `M1`/`M2` that do not exist in that netlist. Copper to edge 0.7 mm: the DSN boundary was inset 0.5 mm (Freerouting keeps 0.2 mm to it). |
| GND | Pours on F.Cu and B.Cu (priority 0, 0.2 mm clearance, inset 0.75 mm from the outline). SMD GND pads connect solid, through-hole pads with thermal spokes (0.2 gap, 0.3 spoke). The pours were exported to Specctra as planes. |
| Router | Freerouting 2.0.1, headless, `timeout 600`, own output dir per attempt. The JAR needs Java 21 (class file 65); the Java 17 on the host cannot start it. A Temurin 21.0.9 JRE bundled in a VS Code extension under `/home/user/.antigravity/...` was used, read-only. No Freerouting process is left running. `-mp` is ignored (DRV8874 ran 110 passes, 8 min 24 s). |
| Import | SES imported into the copy, zones refilled, then `stitch.py` added the minimum number of 0.7/0.3 GND vias that join separate pour islands (union-find over fill islands, greedy on a 0.5 mm grid). |
| Check | `kicad-cli pcb drc --schematic-parity --all-track-errors`, plus pcbnew metrics. |

Attempts: `a0` invalid (net classes were lost, discarded). `a2` is the rule-compliant run (Power 0.8 mm). `a3` is a probe with Power 0.5 mm to see what rule relaxation buys. An earlier `a1` (without the edge inset) hit copper-to-edge errors and is not reported.

## Results

| Metric | TA6586 a2 (0.8 mm) | TA6586 a3 (0.5 mm) | DRV8874 a2 (0.8 mm) | DRV8874 a3 (0.5 mm) |
| --- | ---: | ---: | ---: | ---: |
| Freerouting passes / wall time | 14 / 45 s | 21 / 42 s | 110 / 8 min 24 s | 20 / 1 min 27 s |
| Unrouted connections, non-GND | 3 | 5 | 11 | 11 |
| Unrouted items, GND (pour islands, DRC) | 8 | 8 | 9 | 5 |
| DRC errors (excluding unrouted) | 3 (starved thermal) | 7 (starved thermal) | 5 (starved thermal) | 3 (starved thermal) |
| DRC clearance / short / edge / hole errors | 0 | 0 | 0 | 0 |
| DRC warnings | 38 (9 lib mismatch, 29 text height) | same | same | same |
| Schematic parity issues | 0 | 0 | 0 | 0 |
| Track length total, mm | 1662 | 1728 | 1644 | 1702 |
| of which at 0.8 mm / 0.5 mm | 455 | 444 (0.5) | 342 | 298 (0.5) |
| Vias total (stitching GND vias in brackets) | 51 (8) | 55 (7) | 58 (7) | 62 (7) |
| Nets with no copper except pour | 1 (GND) | 1 | 1 (GND) | 1 |
| GND pour area F / B, mm2 (board about 3040 each) | 1497 / 1650 | 1542 / 1706 | 1622 / 1438 | 1778 / 1763 |
| GND pour islands F / B | 10 / 18 | 8 / 20 | 9 / 19 | 9 / 12 |

Open connections after the rule-compliant run:

| Variant | Open non-GND connections |
| --- | --- |
| TA6586 a2 | `LINE_L` (U15.19 to 3.3V_SEN.6), `SEN_FR` (U20.2 to 5V_SEN.3), `BAT_IN` track stops short of INA237 `U19` pad 8 |
| DRV8874 a2 | all four motor outputs (`M_L_1`, `M_L_2`, `M_R_1`, `M_R_2`, JST pad to driver pin 8 / 10), `BAT_SYS` to VM pin 11 of both drivers (`C9`/`U6`, `U7`), `BIN_R`, `MOTOR_VREF`, one `3.3V` gap, `BAT_IN` to `U19` pad 8, `BAT_IN`/`R4` pad to the SCL area |

The 0.5 mm probe did not fix the DRV8874 motor outputs: width is not the cause there. The HTSSOP-28 (0.65 mm pitch, GND pad and two ground pins between the outputs) next to the JST connectors blocks 0.8 or 0.5 mm copper in 2D. A hand-drawn solution would need to move parts.

Pictures (orange = Power class, red/blue = signals, pink/light blue = GND pour, yellow = vias; large dark areas are pour that was removed because it has no connection): [TA6586 a2](img/two-layer-TA6586-a2.png), [DRV8874 a2](img/two-layer-DRV8874-a2.png), [TA6586 a3](img/two-layer-TA6586-a3-relaxed.png), [DRV8874 a3](img/two-layer-DRV8874-a3-relaxed.png).

## Return paths and GND splits (a2, computed from the fill)

GND path = shortest path through GND copper on both layers (0.2 mm raster, layer change only at vias and through-hole pads). Straight line = pad centre to pad centre.

| Variant | Path | Straight, mm | Through copper, mm | Detour |
| --- | --- | ---: | ---: | ---: |
| TA6586 | U6 GND (pin 3) to XT30 GND | 27.8 | 35.3 | 1.27 |
| TA6586 | U7 GND to XT30 GND | 15.0 | 22.0 | 1.46 |
| TA6586 | bulk cap C11/C13/C14 GND to U6 GND | 21 to 35 | 57 to 79 | 2.2 to 3.0 |
| TA6586 | bulk cap C11/C13/C14 GND to U7 GND | 21 to 26 | 32 to 66 | 1.5 to 2.6 |
| DRV8874 | U6 GND pins to XT30 GND | 27 to 33 | 26 to 32 | 0.95 to 1.15 |
| DRV8874 | U7 GND pins to XT30 GND | 14 to 20 | 76 to 82 | 4.1 to 6.1 |
| DRV8874 | C11 to U6 / U7 GND | 17.5 / 15.9 | 18.1 / 40.5 | 1.0 / 2.6 |
| DRV8874 | C13, C14 to U6 / U7 GND | 11 to 27 | 52 to 82 | 2.2 to 6.3 |

Worst motor-current return: DRV8874 right driver (U7) to the battery connector, 80 mm of copper for a 14 mm straight line, and C14 to U7, 71 mm for 11 mm. TA6586 is better but its bulk-cap-to-driver return is still 2 to 3 times the straight distance.

Signal reference (share of the track length with GND copper on the opposite layer, and longest stretch without it):

| Net | TA6586 | DRV8874 |
| --- | --- | --- |
| SCL | 40 %, gap 12.3 mm | 47 %, gap 11.5 mm |
| SDA | 52 %, gap 8.6 mm | 49 %, gap 8.9 mm |
| SEN_L / SEN_R | 34 % / 40 %, gaps 13.8 / 8.3 mm | 5 % / 21 %, gaps 9.4 / 6.0 mm |
| AIN_L / BIN_R, BIN_L | 2 %, gap 20.8 mm / 0 to 29 % | 36 % / 16 %, gap 19.1 mm |
| VBAT (ADC divider) | 30 %, gap 13.2 mm | 63 %, gap 2.2 mm |
| INA_INP / INA_INN (shunt sense) | 51 % / 95 % | 82 % / 91 % |
| SW_BUCK | 100 % | 100 % |

GND is split in these places (from `stitch.json`): TA6586 main pour holds 45 pads; separate fragments remain around `KEY1`/`TP4`/`U24` (80 mm2), `C29`/`U20`/`U22` (29 mm2), `Q1`, `R23`/`R3`, `C17`, `U21`, `C26`, `U17` pin 7, 8 fragments in all. DRV8874 main pour holds 50 pads; fragments at `C27`/`DP0`/`R18` (90 mm2), `TP4`, `5V_SEN` pin 10 and others, 9 in all. The splits are caused by the signal and 0.8 mm tracks that run across the board: the 0.8 mm motor and battery tracks cut the pour into a left and a right half, joined only by the few vias that fit. Fragments with a single pad can be fixed by hand with a short track or a moved via; those on the opposite side of a power trunk cannot be fixed without re-routing.

## Copper capability (calculation)

Inputs: 1 oz copper (35 um) from the fabrication rules; motor stall 1.5 A per motor at 6 V (HANDOFF, Pololu datasheet), giving 3.0 A total for the 3 A case. The stall peak is an assumption: a 6 V motor with winding resistance 6 V / 1.5 A = 4 ohm, connected at full duty to a 3S pack of 12.6 V, gives 3.15 A per motor, 6.3 A for both. This ignores driver resistance and inductance, and applies to TA6586 (no current limit). DRV8874 limits near 1.5 A per channel (setpoint to be bench-checked), so its stall peak is about 3 A. IPC-2221 external: `I = 0.048 * dT^0.44 * A^0.725`, A in mil2, A = width x 1.378 mil (1 oz). Resistance `R = rho L / (w t)`, rho 1.72e-8 ohm m, 35 um, so 0.49 mohm per square at 20 C.

| Current | Width needed, dT 10 K | dT 20 K | dT 30 K | Offered by the 2-layer routing (0.8 mm Power class) |
| --- | ---: | ---: | ---: | --- |
| 1.5 A (one motor) | 0.53 mm | 0.35 mm | 0.27 mm | 0.8 mm gives about 9 K |
| 3.0 A | 1.37 mm | 0.90 mm | 0.70 mm | 0.8 mm gives about 24 K, below the 0.9 mm line for 20 K |
| 6.3 A (TA6586 stall, calc) | 3.8 mm | 2.5 mm | 1.95 mm | not met: 0.8 mm would reach about 130 K |

A 0.8 mm track is therefore acceptable for 1.5 A and marginal for 3 A, and does not carry a 6 A stall. The 4 mm wide strips needed for 6 A do not fit between the parts on this board in 2 layers; the pour of the 4-layer plan (or 2 oz copper, which the rules reject for 0.15 mm tracks) would be needed. Stall bursts are short, so the thermal limit is soft; the voltage drop and the supply dip matter more.

Voltage drop on `BAT_SYS` (calc, 0.8 mm, 35 um, 20 C): 18 mohm per 30 mm of track. Total `BAT_SYS` track length in the routed boards (all branches, so an upper bound for any one path): TA6586 106 mm, DRV8874 166 mm. Assuming a 45 mm path to the farthest driver: 28 mohm, 83 mV at 3 A, 174 mV at 6.3 A. With a vias (about 1 mohm each) and the shunt `R4` the drop is dominated by the track. This is acceptable at 12 V and unattractive at 6 V motor stall with a 2S pack at low charge; the real path length per net was not extracted from the copper.

## Verdict

| | TA6586 | DRV8874 |
| --- | --- | --- |
| Routable on 2 layers as placed | **No, but close.** Three open connections remain automatic; two are signal nets, one is a 0.3 mm pad. Hand finishing is probably possible. | **No.** Eleven non-GND connections open, including all four motor outputs and the driver supply pins. |
| What must move or relax | Hand-route `LINE_L`, `SEN_FR`, `BAT_IN` into `U19`; allow GND fragments to be tied with tracks. Motor outputs on the TA6586 (4 x 17 mm at 0.8 mm) route. Needs a decision that stall peak is limited by firmware, or a wider supply trunk. | Move `U6` and `U7` or the JST connectors `M1`/`M2` to open a path of 0.8 mm for the outputs; give the VM pins a wider fan-out on B.Cu; alternatively reduce the output copper to 0.4 mm for the first prototypes (not recommended, 1.5 A). Needs a re-placement, not a rule change. |
| Rule relaxation that helps | Power 0.5 mm did not help in the probe (5 open). Track/space 0.15 for signals could free a few fan-outs: not tested. | Power width alone does not help (11 open at 0.8 and 0.5 mm). |
| Motor return path | Detours 1.3 to 1.5 (driver to battery), 2.2 to 3.0 (bulk cap to driver) | One driver 4 to 6 times (U7), one about 1.0 |
| Reference for 3.3 V logic | Weak: I2C 40 to 52 % covered; sensor lines down to 2 % | Weak: I2C 47 to 49 %; some sensor lines at 5 to 21 % |
| Switching buck loop | `SW_BUCK` 6.4 mm with GND copper under it; input cap C32 needs a via to GND (7.7 mm away). Usable, but there is no solid plane under the loop. | same |

Expected EMC/noise cost against the 4-layer plan (qualitative, not simulated): the inner GND plane under every signal is replaced by a pour with islands and detours, so the return of the motor PWM currents and of the 600 kHz-class buck edges is larger than planned and shares copper with the sensor and I2C references. Expect more PWM ripple coupling into the 3.3 V and ADC lines (`VBAT`, line sensors), and higher conducted/radiated emission at the buck frequency. This board has no regulatory EMC target stated; for a robot the practical risk is sensor false triggers and ADC noise when the motors start and stall. The 4-layer plan removes this by design and is not equalled by any rule change tested here.

Rough cost difference: no price is stated because bare-board prices at Elecrow, JLCPCB and PCBWay are quote-only. The saving depends on: the 4-layer versus 2-layer price per 100 x 100 mm panel at the order quantity; whether the fabricator charges an engineering or setup fee for 4 layers; whether the panel size and board thickness stay at 1.6 mm; whether the assembly price changes (it should not: same parts, same sides); respin risk and the engineer time for hand-routing the 2-layer board (the TA6586 would need a re-check of every pour island, the DRV8874 a new placement); and whether 2 oz copper would be needed for 3 A and above (rejected by the 0.15 mm rule).

## Recommendation

Keep the 4-layer plan for both variants. If a 2-layer variant is wanted for cost, TA6586 is the only candidate: finish it by hand, accept the weaker reference under the sensor and I2C lines (or move the I2C and the VBAT divider), and treat 6 A stall as a firmware limit. The DRV8874 variant does not route on 2 layers without a new placement.

Not done: no 4-layer autorouting for comparison, no EMC simulation, no thermal or voltage-drop measurement, no hand routing of the remaining connections, and the `BAT_SYS` drop uses an assumed 45 mm path. DRC passes on the produced boards only apart from the listed unrouted connections and starved-thermal errors.
