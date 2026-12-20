# Mini Sumo RP2040 schematic and board review

Review date: 20 December 2026. The project needs schematic and PCB synchronization before assembly. The most critical items are the battery divider, USB and battery power, and connector mechanics.

The owner later confirmed that this review covered unbuilt Rev 2. The fabricated board is Rev 1. [Rev 1 EasyEDA archive](../../boards/revisions/1/EasyEDA-rev1-fabricated-2026-12-19.zip).

## Files checked

- [Rev 2 updated EasyEDA schematic](../../boards/revisions/2/Schematic_Mini_sumo_rp2040_fix_updated.json) contains 39 electrical components and 145 pins.
- [Saved KiCad PCB](../../boards/revisions/2/BackupProjects_danilae007_personal_0_20261219.kicad_pcb) contains 38 electrical components, 139 unique reference-pin pairs, and four mounting holes.
- From the electrical graph, the PCB still contains R4 and R10. JP1, U16, and C17 exist only on the schematic. Pin 14 of `5V_SEN` sits on `3.3V` on the PCB, while the schematic assigns it to `FC_VSEL`. Other shared named pins match. Value comparison shows 10 mismatches, listed below.
- KiCad 10.0.9 after zone refill showed 85 errors, 337 warnings, and 0 unconnected items for the saved PCB. EasyEDA built-in ERC and KiCad schematic-to-board checks were not run. Matching used the EasyEDA source electrical graph and PCB pads. [Fresh DRC report](DRC-recheck-2026-12-20.json)

## Confirmed configuration

- Cytron MAKER-OBJECT sensors mount in the chassis and connect to the PCB by wire. The 1×15 header is the harness connector.
- Two 50:1 Micro Metal Gearmotor HPCB 6 V motors. For Pololu #3063, 650 rpm and 150 mA no-load, and 1.5 A stall at 6 V, are confirmed. The guide for two channels is 3 A combined on the 6 V rail at simultaneous cold start or stall, with extra margin when choosing supply and copper. Pololu publishes stall current as an extrapolation. [Pololu datasheet, 50:1 HPCB plot](../datasheets/Pololu-Micro-Metal-Gearmotors-rev-6-2.pdf#page=46)
- Battery 2S–3S LiPo HV. For 4.35 V per cell the maxima are **8.70 V (2S)** and **13.05 V (3S)**. Check charge limit, discharge cutoff, and current capability of the actual pack against its markings and datasheet. [Gens Ace/Tattu LiHV reference manual](../datasheets/GensAce-Tattu-LiHV-manual.pdf)

### Power-stage calculation

| Source | Full charge | ADC with R1 = 33 kohm, R3 = 10 kohm | Current of one stalled motor with direct voltage applied |
| --- | --- | --- | --- |
| 2S LiHV | 8.70 V | 2.02 V | about 2.2 A |
| 3S LiHV | 13.05 V | 3.03 V | about 3.3 A |

The last column is an estimate from a 4 ohm equivalent taken from 6 V / 1.5 A. It excludes driver drop, battery sag, winding heat, and current limiting. On 3S LiHV, about 0.95 V remains between full-charge battery voltage and the TA6586 14 V upper operating limit. Transient margin needs a separate check.

To support both batteries, a separate **6 V motor rail** is preferred, with short-term margin above 3 A and control of braking spikes. If a loaded 2S input falls below the regulation floor, a buck-boost converter is needed for constant 6 V. Logic and sensors get separate stable 5 V. Direct motor power from the battery needs a separate case for allowed pulses, hardware current limit, and overvoltage protection. PWM duty limiting alone leaves pulse amplitude equal to battery voltage. [Pololu on energy returning to the supply](https://www.pololu.com/category/249/shunt-regulators), [TA6586](../datasheets/TA6586-C128851-datasheet.pdf)

## 1. Fix schematic and board before ordering

| Node | Review result and required action |
| --- | --- |
| R1/R3, battery ADC | Fit **R1 = 33 kohm** on the battery side and **R3 = 10 kohm** on the GND side. With those values, full-charge 2S/3S LiHV calculates to 2.02/3.03 V. Current PCB labels `10 kohm / 33 kohm` give 6.68/10.02 V on GPIO26. Correct PCB and BOM values before power-up. [Raspberry Pi RP2040, § 5.5.3](../datasheets/RP2040-datasheet.pdf#page=592) |
| U4 and 5 V supply | Matek pinout matches, including two GND pins. MBEC2A is rated for **7–21 V** input and **1.5 A continuous**. For a 2S battery, choose a converter that holds 5 V at the minimum working voltage under load, or confirm the working range and cutoff by measurement. For 3S LiHV, account for 13.05 V at the input and braking transients. Check that the 12 V jumper on the Matek itself is open. [Matek MBEC2A](../datasheets/Matek-MBEC2A-manual.pdf) |
| USB on U15 | On Waveshare RP2040-Zero, the external 5 V pin and USB VBUS share a net. With the battery connected, BEC output and USB are tied together. Provide BEC disconnect during programming, or isolation that accounts for the module's internal VBUS connection. On the first bench, apply power through one path only. [Waveshare RP2040-Zero schematic](../datasheets/Waveshare-RP2040-Zero-schematic.pdf) |
| SEN_FC and JP1 | Schematic selection is correct for a digital sensor. JP1 1–2 gives 3.3 V; JP1 2–3 gives 5 V. For Cytron use only position 2–3. U16 is powered from 3.3 V, accepts up to 5.5 V, keeps signal polarity, and outputs 3.3 V logic through R16 into GPIO9. Add JP1/U16/C17 to the PCB, remove the direct pad-14 connection to 3.3 V, and remove the old R4/R10 divider. Label jumper positions. At 3.0 V buffer VCC, the minimum falling threshold of 0.89 V is close to the sensor LOW maximum of 0.8 V. Check transitions with motors running. [TI SN74LVC1G17](../datasheets/TI-SN74LVC1G17-datasheet.pdf#page=6), [Cytron MAKER-OBJECT](../datasheets/Cytron-MAKER-OBJECT-datasheet.pdf#page=3) |
| Four side sensors | On the schematic R11–R14 = **49.9 kohm** series and R5/R6/R7/R9 = **68 kohm** to ground. The PCB shows 10 kohm and 20 kohm. The new pair with ±1% tolerance and input leakage up to 1 uA limits the high level to about 3.23 V at 5.5 V sensor output. HIGH margin depends on the module internal pull-up, whose value is unpublished. On the prototype, disable GPIO pull-ups and measure each channel at minimum supply with motors on. HIGH ≥ 2.0 V and LOW ≤ 0.8 V with margin are required. For a new revision, 5 V-tolerant input buffers powered from 3.3 V are preferred. [Cytron MAKER-OBJECT](../datasheets/Cytron-MAKER-OBJECT-datasheet.pdf#page=3), [RP2040 thresholds](../datasheets/RP2040-datasheet.pdf#page=592) |
| Sensor harness | Five triads on the 1×15 header are used for cable connection. Join contacts by GND, supply, and OUT markings. Cytron needs 5 V, including JP1 2–3 on the center port. Route OUT next to the matching GND, keep the harness away from motor wires, and check levels while motors switch. For assembly, mark both ends of the harness or choose keyed connectors. [Cytron pins](../datasheets/Cytron-MAKER-OBJECT-datasheet.pdf#page=2) |
| U6/U7, M1/M2 | TA6586 pins and the 5–6 / 7–8 joins match the datasheet. The TA6586 table lists typical HIGH as 3.5 V at VCC = 6 V. Direct 3.3 V control must be confirmed across the chosen supply range, or level matching with guaranteed levels and a defined reset state must be used. For HPCB 6 V, stall current at nominal voltage is 1.5 A per channel. Allowed TA6586 current on this layout depends on heat spreading and temperature. Direct power from 2S/3S LiHV raises start currents; see the calculation above. Motor traces on the PCB are 1 mm wide, and M1/M2 sit in the projection of U7/U6 packages on the same side. For simultaneous assembly, move the connectors and choose them for motor current. [TA6586](../datasheets/TA6586-C128851-datasheet.pdf#page=2), [DRC](DRC-recheck-2026-12-20.json) |
| C9/C10, C11/C13/C14, C15/C16, C17 | The 100 nF plus 470 uF pair matches the typical TA6586 circuit. C9/C10 and C15/C16 are listed as 0805 100 nF 50 V. C17 = 100 nF at U16. C11 and C13 are listed as Honor RVT1A471M0607 **10 V**. The same part number is assigned preliminarily to C14. On the shared battery rail, 10 V parts are not allowed for 3S LiHV. Choose capacitors with margin to 13.05 V and measured spikes. For the raw rail, consider 25 V and recheck footprint sizes. After supply split, C11/C13 on regulated 6 V may keep 10 V if measured transients stay within rating. [TORCH ceramic](../datasheets/Torch-CT41G-C126469.pdf), [Honor RVT1A471M0607](../datasheets/Honor-RVT1A471M0607-C87858.pdf) |
| OLED DP0 | GPIO3 on RP2040 is I2C1 SCL, GPIO4 is I2C0 SDA. Current SDA on GPIO3 and SCL on GPIO4 work for software I2C. For hardware I2C, one option is GPIO4 SDA, GPIO5 SCL, and moving BIN_L, for example to free GP27 if routing is confirmed. Check the four-pin order of the actual display module and its pull-ups to 3.3 V. [RP2040 GPIO table](../datasheets/RP2040-datasheet.pdf#page=14), [SSD1306](../datasheets/SSD1306-controller-datasheet.pdf) |

## 2. Other components and interfaces

| Node | Result |
| --- | --- |
| TSOP34838 | Pin numbers and 3.3 V supply fit. Add a local RC filter from the Vishay typical circuit, for example 100 ohm and 1 uF, near VS. Check start-signal reception with Cytron sensors running, because both nodes use 38 kHz. [Vishay](../datasheets/Vishay-TSOP34838-datasheet.pdf), [Cytron](../datasheets/Cytron-MAKER-OBJECT-datasheet.pdf) |
| HC-06 U13 | UART is crossed correctly. Check pin order, supply of the actual adapter board, and keep-out under the antenna. [HC-06 reference datasheet](../datasheets/HC-06-Linvor-datasheet.pdf) |
| KEY1/KEY3 buttons | PCB holes form a 6.50 × 4.50 mm rectangle, matching the button drawing. R2/R8 10 kohm pull-ups to 3.3 V fit. KEY3 grounds the shared START line, so an external start module must allow that connection. If the module output actively drives high, provide isolation or a separate input. [Hroparts drawing](../datasheets/Hroparts-K2-1102DP-E4SW-04-C136684.pdf) |
| XT30U-M | Schematic polarity is 1 = plus, 2 = GND. XT30U-M is normally soldered to wires. For cable mounting, provide strain relief. For rigid mounting, choose a board-mount XT30 and use its own pad drawing. [XT30U documentation](../datasheets/AMASS-XT30U-spec.pdf) |
| Line sensors and R15 | LINE_L/LINE_R connector supplies 3.3 V, and outputs go straight into GP29/GP28. Supply, level, and ADC/GPIO mode compatibility depend on the sensor model. R15 joins GPIO9 to the SERVO net with no separate connector in the current revision. If no servo is planned, remove R15 from the BOM. For simultaneous servo and SEN_FC, assign two GPIOs. [Schematic](../../boards/revisions/2/Schematic_Mini_sumo_rp2040_fix_updated.json) |

## 3. Layout and optimizations

1. **Fix outline and footprints.** Close the outer outline, check 29 edge-clearance violations, 24 keepout violations, and four through-hole pads in neighboring component courtyards. Check local clearances against the chosen fabricator's rules. Check USB and JP1 access in the assembled chassis.
2. **Rework power nets.** Size traces and return path for 1.5 A per motor at 6 V and 3 A combined as the starting guide, then refine from measured peaks, copper thickness, and allowed heating. Use short wide power and driver-output pours. Place local capacitors at VCC/GND. Recheck XT30U thermal connections and the center-sensor GND pad. DRC lists eight thermal-connection issues and 16 auxiliary 0.25 mm holes at XT30U.
3. **Reduce reset and false-trigger risk.** Calculate 5 V and 3.3 V budget including module start. Arrange power return so motor currents do not flow through sensor and ADC ground. Add a pad for a 10–100 nF capacitor on the VBAT input near GPIO26 and calibrate the ADC against a meter. Check noise at start, reverse, and braking.
4. **Simplify assembly and debug.** Mark voltage and OUT at each sensor port, and polarity at the battery and electrolytics. Bring out VBAT, 5V, 3.3V, GND, START, and SEN_FC_OUT test points. Fix 40 paste apertures on resistors and ceramics before ordering a stencil. Review copper, mask, paste, silkscreen, and drill Gerbers after a new DRC.
5. **Freeze parts before the next layout.** Confirm battery model, cutoff, and current capability, HC-06 and OLED versions, line-sensor models, and the start module. After schematic and board sync, run standard ERC, DRC, and BOM check. On the first bench, measure VBAT at the ADC, all sensor levels, and rail voltages at start of both motors.

The schematic and PCB were not edited during this review.
