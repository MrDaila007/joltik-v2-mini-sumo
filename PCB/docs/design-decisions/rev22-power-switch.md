# Rev 2.2: board power switch (proposal)

Date: 2026-12-22. Status: implemented on both boards 2026-12-22, not independently reviewed; see [layout report](../../reports/review/2026-12-22-rev22-power-switch-layout.md).

Labels: **datasheet** (AOS AO4447A Rev.5.1), **live** (JLCPCB parts API, read 2026-12-22), **calculated**, **simulated** (ngspice, own level-1 FET model, not a vendor model), **estimate**.

## Circuit

High-side P-MOSFET between XT30 + and `BAT_IN`. The XT30 + pin becomes a new net `BAT_RAW`; everything that is on `BAT_IN` today stays on `BAT_IN`, downstream.

```
XT30+ (BAT_RAW) --S  Q2  D-- BAT_IN -- R4 -- BAT_SYS
Q2 G -- R31 470k -- BAT_RAW          (default off)
Q2 G -- C41 4.7uF -- BAT_RAW         (holds Vgs near 0 when the battery is plugged in)
Q2 G -- C40 100nF -- BAT_IN          (Miller capacitor: sets the output ramp)
SW1 pin 2 (common) = Q2 G
SW1 throw ON  -- R32 47k -- GND
SW1 throw OFF -- R33 1k  -- BAT_RAW  (fast turn-off)
```

Changes to the requested topology, with reasons:

| Change | Reason |
|---|---|
| SPDT, not SPST; OFF throw through 1k to source | With only 470k and a Miller capacitor, gate discharge is about 5 uA, so the output could fall at only about 50 V/s. Under motor load the FET would sit in its linear region for about 0.2 s, several joules (**calculated**) |
| C41 gate-source | With a Miller capacitor alone, plugging in the battery with the switch ON divides the step into the gate (12 V of 12.6 V) and the FET turns on hard with no inrush limit (**calculated**). With 4.7 uF the step is 0.3 V |
| Resistors in both throws | Switch contacts never touch a rail directly, so a make-before-break switch cannot short the battery |
| No gate zener | Vgs max = 12.6 V x 470/517 = 11.5 V, rating +-20 V (**datasheet**). C41 covers the plug-in edge. The FET also has gate ESD protection |

## Parts

References checked against both schematics: Q1, D1, R30, C39 are the highest used; SW is unused.

| Ref | Part | LCSC | JLC type | Stock (live) | USD (live) |
|---|---|---|---|---|---|
| Q2 | AOS AO4447A, P-ch 30 V, SOIC-8 | [C125867](https://www.lcsc.com/product-detail/mosfets_alpha-omega-semicon-ao4447a_C125867.html) | Extended | 2580 | 0.57 (1), 0.47 (10) |
| SW1 | SHOU HAN MSK12C02, SPDT, right-angle SMD, 12 V 50 mA | C431540 | Extended | 229092 | 0.05 |
| R31 | 470k 0603 | C23178 | Basic | 1124466 | 0.002 |
| R32 | 47k 0603 | C25819 | Basic | 4810446 | 0.003 |
| R33 | 1k 0603 | C21190 | Basic | 31914026 | 0.002 |
| C40 | 100nF 50V 0603 (already on the BOM) | C14663 | Basic | - | 0.004 |
| C41 | 4.7uF 25V X5R 0805, CL21A475KAQNNNE | C1779 | Basic | 1545475 | 0.019 |

- No Basic or Preferred P-channel above about 5 A was found (live search), so Q2 and SW1 add two Extended feeder fees, 2 x 3.07 USD per order in Economic.
- AO4447A (**datasheet**): Vds -30 V, Vgs +-20 V, Rds(on) max 5.8 mohm at -10 V, 8.2 mohm at -4.5 V, Id 14.5 A at TA 70 C, Vth -1.2 to -2.2 V, RthJA 75 C/W max (1 in2, 2 oz), Qg 93 nC.
- Cheaper fallback: AOS AO4407A C16072 (+-25 V, 17 mohm at -6 V, 30121 pcs, 0.34 USD). Loss about doubles.
- Switch footprint: KiCad `Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02`. Which slider position is ON depends on the pin order: check it on the datasheet (LCSC blocked the download, **not read**). Pin 2 = common is assumed.
- The switch is rated 12 V; on 3S it sees up to 12.6 V at microamps. Accepted as **estimate**.
- THT right-angle alternative: SHOU HAN SK12D07VG3, C431547, 50 V 0.5 A, 72427 pcs, 0.033 USD (**live**). Dimensions not verified, no KiCad footprint. Hand-soldered.

## Loss and temperature (Q2)

P = I^2 x Rds. Rds taken as 8.2 mohm x 1.25 hot (**estimate** of the temperature factor). RthJA: 75 C/W datasheet; 90 C/W assumed for 1 oz and smaller pours (**estimate**, not measured).

| Case | Current | Loss | Rise at 75 / 90 C/W | Drop |
|---|---|---|---|---|
| TA6586, both motors stalled + 0.3 A logic | 6.6 A | 0.45 W | 33 / 40 C | 54 mV |
| DRV8874, both at 1.5 A limit + 0.3 A | 3.3 A | 0.11 W | 8 / 10 C | 27 mV |

The stall and logic currents are assumptions carried from the task. All **calculated**.

## Soft start and turn-off

Ramp: I = C x Ig / Cgd, with Ig about (Vg - 2 V) / 43k. Bulk 1500 uF (3 x 470, C14 hand-fitted) plus 0.05 A load.

| Result (**simulated**, Vth 1.2 to 2.2 V) | 2S 8.4 V | 3S 12.6 V |
|---|---|---|
| Peak current, plug-in with switch ON, or switching ON | 1.7 to 2.0 A | 3.0 to 3.3 A |
| Time to 90 % (includes gate delay) | 40 to 95 ms | 30 to 65 ms |
| Peak FET power / energy | 8 W / 54 mJ | 20 W / 119 mJ |
| Switch OFF under load (6.3 A / 3.3 A): FET energy | below 5 mJ | below 2 mJ |

Script: [`rev22_power_switch_sim.py`](../calculations/rev22_power_switch_sim.py) (asserts peak below 5 A and clean turn-off).

SOA (**datasheet** figure 9, read by eye, TA 25 C, 1 in2 board): the 10 ms line is about 5 A at 12.6 V, above the 3.3 A ramp; the 100 ms line is about 1.4 A at 12.6 V, but the ramp itself (output rising) lasts only about 6 ms at 3.3 A, with falling Vds. Energy 0.12 J = C V^2 / 2. Judged acceptable; measure the ramp on the first board. A load that draws current during the ramp, or a shorted output, is not protected: there is no current limit or fuse.

## Placement (both boards, TOP)

The bottom-right corner below XT30U is free of top courtyards and THT pads on both boards. Bottom edge = y 120.48 (opposite the sensors). Coordinates are KiCad board mm, footprint centres.

| Ref | x, y | Rotation |
|---|---|---|
| Q2 | 174.0, 115.9 | S pins (1-3) up toward XT30 +, D pins down (KiCad SOIC-8 at 270) |
| SW1 | 181.2, 118.33 | 0; actuator points down, sticks out 0.7 mm past the bottom edge |
| R31, R32, R33 | 178.0 / 179.5 / 181.0, 114.0 | vertical |
| C40 | 182.5, 114.0 | vertical |
| C41 | 185.0, 114.65 | vertical |

Actuator reach: bottom edge at x 181.2, y 120.48 (tip about y 121.2). Sketches: [TA6586](../../reports/review/img/rev22-power-switch-TA6586.png), [DRV8874](../../reports/review/img/rev22-power-switch-DRV8874.png). Red = new courtyards, purple = Q2 pads, magenta = `BAT_RAW`, blue = new `BAT_IN` path, faint lines = existing F.Cu. The sketch overlap check found no courtyard, THT-pad or edge clash (hole keep-out taken as r 2.75 mm, **estimate**). C40 is close to the hole at (183.61, 109.75): check the screw head.

### Power copper

- `BAT_RAW`: F.Cu pour from the XT30 + pad down to Q2 pins 1-3, at least 3 mm wide, about 3 mm long.
- `BAT_IN`: from Q2 pins 5-8 west, then north in the free corridor x 169.0 to 171.6, into R4 pad 1. Width 2.6 mm (same as the existing track), length about 19 mm, about 4 mohm and 0.18 W at 6.6 A (**calculated**, 35 um). IPC-2221 external: about 20 C rise at 6.6 A (**calculated**). Add a parallel B.Cu pour with stitching vias where the bottom allows.
- Delete the present 2.6 mm XT30-to-R4 track and the B.Cu `BAT_IN` stubs that land on the XT30 + pad (TA6586: also re-feed TP10 from the R4 side).
- Motor copper, R4, R5, R6 and the INA237 Kelvin taps do not move.
- Existing signal tracks to reroute: TA6586 one F.Cu diagonal through the corridor and one along the right edge; DRV8874 check vias under the new parts (In2 `BAT_SYS` pour stays).
- Gate node is high impedance: keep R31, C41 next to Q2 and the gate track short.

## Off state and back-feed

- Battery to board: only Q2 leakage, 1 uA max at 25 C, 5 uA at 55 C (**datasheet**, at 30 V). R31 and R33 sit between gate and source and draw nothing. On state the switch network draws 24 uA at 12.6 V.
- The INA237, VBAT divider (R1 on `BAT_IN`), buck, drivers and D1 are all after Q2, so all unpowered. The VBAT reading stays correct; it sees about 55 mV less than the pack at stall.
- Body diode conducts from `BAT_IN` to the battery only, so motor regeneration still reaches the battery when Q2 is off, and there is **no reverse-polarity protection** (same as today; XT30 is keyed).
- D1 (DRV8874) is downstream. The soft ramp also removes the plug-in overshoot on `BAT_SYS` (round 5 item AC-1), as long as the switch is used or C41 holds.
- **USB is a separate path.** With USB plugged in, the RP2040-Zero and its 3.3 V stay powered regardless of SW1. JP2 is open by default. If JP2 is bridged, USB also powers `+5V`, which back-feeds `BAT_SYS` through L1 and the AP63205 high-side body diode, and on to `BAT_IN` and, through Q2's body diode, to the XT30 pin when no battery is fitted (**estimate** from topology, about 4 V; module 5 V pin circuit not verified). The battery itself is not charged. JP2 is nevertheless the only battery feed to the RP2040-Zero, so **bridge JP2 for battery operation** (2026-12-24). With it bridged, this back-feed is enough to run the motors from the USB port. **USB isolation rule:** program over USB only with the battery disconnected or SW1 OFF; no motor tests or start command on USB power only; open JP2 for motor tests with USB serial connected (battery powers `+5V`) and for USB-only service, then bridge it again for matches.
- **Pack and motor limits (2026-12-24).** The TA6586 board is 2S only (no rail clamp). The bridges apply pack voltage, so motor rating must match the pack: 6 V motors on a full 2S pack (8.4 V) are overdriven. Limit PWM in firmware or use motors rated for the pack.

## Risks and open items

1. Slider left between positions while the motors run: only 470k turns Q2 off, a slow linear-region transition that can exceed SOA. A normal flick is safe.
2. Fast battery contact bounce or re-plug within milliseconds is not soft-started (C41 still charged).
3. Microamp contact current in a cheap slide switch may be unreliable when oxidised; failure direction is off.
4. An actuator overhanging the edge can be bumped in a match and cut power. Consider a chassis guard.
5. Panel: the TA6586 bottom edge faces the 2 mm gap to the DRV8874 board and the DRV8874 bottom edge faces a rail. Check that no mouse-bite tab is at x about 181 and that JLCPCB accepts the overhang.
6. Not done: schematic, ERC, layout, DRC, mechanical fit with chassis and XT30 mating plug, vendor SPICE model, bench measurement, independent review.

## Sturdier switch options

2026-12-22. The owner rejected MSK12C02 (breaks too easily) and named four switches sold by [belchip.by](https://belchip.by) in Minsk. This section **replaces SW1 and the "Placement" section above**. Circuit and values do not change.

### The four shop parts

All four are listed as ON-ON SPDT (shop page), KLS Electronic. Shape is from the shop photos. Stock and price: shop pages, 2026-12-22.

| Rank | Shop name (code) | Shape | Stock, BYN | Drawing |
|---|---|---|---|---|
| 1, recommended | L-KLS7-SS04-12F23-EG4 (42982) | right-angle, 3 pins, 2 frame legs | 142, 0.26 | [KLS PDF](https://img.klsele.com/admin/product_upload/20120515151833KLS7-SS04-12F23.pdf), read |
| 2 | L-KLS7-SS04-12F23EG7 (42983) | same, 7 mm knob | 3, 0.26 | same. Longer lever, sticks out 3 mm more |
| 3 | L-KLS7-SS12F44-G5 SS12D01G4 (54591) | **straight**, knob on top | 66, 0.72 | no KLS drawing found; same-type drawings from other makers |
| 4 | KHB1 06 2W2D42 (02653) | right-angle, 3 pins, 2 legs | 21, 0.29 | **no drawing found**. No dimensions, no footprint. Despite the code it is listed as SPDT, not 2P2T |

**SS04-12F23** (KLS drawing): 0.5 A 50 V, 10000 cycles, 100 to 800 gf (range for the series), travel 3 mm along the edge. Body 13 wide x 6.7 deep x 5.7 high; knob 3 x 3 x L (4 for EG4, per the knob-height code). Pins 0.8 x 0.4, pitch 3.0, about 3 mm long, 5.9 behind the front face. Pin 2 (middle) is common. Frame legs 0.4 thick at 13 mm outer width; their depth position (about 6.15 behind the front) and width are **scaled from the drawing**: check a bought sample before ordering boards.

**SS12F44** (drawings of [Hroparts C136718](https://www.lcsc.com/datasheet/C136718.pdf) and DEALON C2998807, **not KLS**): body 12.1 x 5.6..5.9 x 6, knob 3 x 3, travel 3.2, pins 3 x 3.0 pitch (hole 0.9), legs 11.6..11.7 apart (hole 1.5). The shop name carries both G5 and G4, so knob height is 5 or 4 mm: measure. SS12D01 in the KLS catalogue is a different, smaller part without legs; the photo does not match it. Needs an opening in the case top, and a finger load on it bends the board. No footprint was made.

### Footprint (rank 1)

`MiniSumo_Motor.pretty/SW_Slide_SPDT_Angled_KLS7-SS04-12F23.kicad_mod` (new; loads in KiCad). Origin at pin 2, +y to the actuator. Pins: hole 1.1, pad 1.8 x 2.2, x -3 / 0 / +3. Legs: hole 1.5, pad 2.0, at x +-6.3, y -0.25. Front face at y +5.9.

### Placement: the switch takes the corner, Q2 moves to the bottom

A 12 to 13 mm body and Q2 do not both fit on TOP in this corner. All SMD parts of the switch circuit go to the BOTTOM, hand-soldered. JLCPCB then places nothing for this circuit, so the two Extended fees disappear.

| Ref | Side | x, y (board mm, centre) |
|---|---|---|
| SW1 | TOP (THT) | pin 2 at 178.0, 113.8; front face y 119.7; rotation 0 |
| Q2 | BOTTOM | 170.3, 117.05 (S toward XT30 +) |
| R31, R32, R33 | BOTTOM | 182.25 / 183.75 / 185.25, 116.4 |
| C41 | BOTTOM | 183.3, 118.87 |
| C40 | BOTTOM | 168.3, 112.9 |

- Knob (EG4) reaches y 123.7: **3.2 mm past the board edge**, above the 2 mm target. Moving the switch further in puts the pins against the XT30 pads and the legs against the mounting hole. A 3 mm knob (EG-3, 2.2 mm overhang) is in the KLS series but was not seen at the shop.
- TA6586: move TP10 (it sits where Q2 goes). DRV8874: move D1 by +0.25, +1.5 (the switch pins go through its old place).
- `BAT_RAW`: B.Cu from the XT30 + lead to Q2 source. `BAT_IN`: B.Cu from Q2 drain up to the existing `BAT_IN` vias at (173.0, 107.7) and (174.3, 107.7); add two or more vias there. Keep 2.6 mm or wider.
- Do not run live F.Cu pours under the metal frame. Connect the frame legs to GND or leave them unconnected.
- Q2 courtyard overlaps the left leg courtyard by 0.2 mm; copper gap is 0.3 mm. The left leg is near Q2: trim it after soldering.
- Sketch check covered courtyards and THT pads, not B.Cu copper or the enclosure. The right leg is about 2.85 mm from the hole centre: check the screw head.
- Sketches (red = SW1 on top, blue = bottom parts): [TA6586](../../reports/review/img/rev22-power-switch-kls-TA6586.png), [DRV8874](../../reports/review/img/rev22-power-switch-kls-DRV8874.png).
- Panel: the 3.2 mm overhang is wider than the 2 mm gap between the boards in the panel, so the switch is soldered after depanelling.

LCSC fallbacks if the shop part is unavailable (listing data only, drawings not studied): G-Switch SK-12F04-G050 C2848876 (right-angle, 12.2 x 4.9, 1 A 24 V, 693 pcs, 0.087 USD); C&K OS102011MA1QN1 C226259 (KiCad footprint exists, smaller, 100 mA 12 V, 4084 pcs, 0.83 USD).

### As built (2026-12-22)

Holes are opened because the drawing is unverified (no sample): pins 1.2 (was 1.1), pads 1.7 x 2.0; frame legs slot 1.8 x 2.1 (was 1.5 round), pads 2.2 x 2.5; legs are unnumbered and unconnected. Positions differ from the table above: see the layout report.
