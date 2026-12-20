# Motor-node assembly on the PCB

Both versions are designed for mounting **discrete ICs on the PCB**. The external remaining source is regulated 6 V for the motors, input J3. Logic 5 V is supplied separately. The [support-parts list](motor-assembly-bom.csv) gives positions, values, packages, and KiCad footprint links through library IDs.

## TA6586 variant

- **U6 and U7** — TA6586, DIP-8 with 7.62 mm row spacing. Fit 100 nF near VCC/GND on each device and 470 uF on the 6 V rail. In layout, keep parallel pairs 5–6 and 7–8 and feed them with wide copper.
- **U17** — SN74LV4T125PWR, TSSOP-14, from 5 V with 100 nF nearby. Route four PWM lines through four channels. Pull TA6586 inputs to GND through R18–R21 at 10 kohm. MOTOR_EN through Q1 controls the common buffer enable. At reset, both inputs of each TA6586 need LOW.
- If the rails come up separately, enable motors after 5 V and VMOT are present. Check operation from 5 V levels on the inputs of the actual TA6586 devices at cold start and after heating.

[TA6586 schematic](../../boards/revisions/2.1/Schematic_Mini_sumo_rp2040_TA6586.json) · [TA6586](../datasheets/TA6586-C128851-datasheet.pdf) · [SN74LV4T125](../datasheets/TI-SN74LV4T125-datasheet.pdf)

## DRV8874 variant

The following parts are provided for **each bridge U6/U7**.

| Net | Component | Placement in layout |
| --- | --- | --- |
| CPH–CPL | 22 nF, X7R 50 V, C18 or C20 | Next to pins 13 and 14, short loop |
| VCP–VM | 100 nF, X7R 50 V, C19 or C21 | Next to pins 12 and 11 |
| VM–PGND | 100 nF, C9 or C10, plus 470 uF C11 or C13 on 6 V | Ceramic as close as possible to VM and PGND, electrolytic next to the bridge |
| IPROPI–GND | 2.2 kohm, R18 or R19 | Short connection to ground. TP1 and TP2 for current measurement |
| VREF | Shared 12 kohm / 10 kohm and 100 nF, R20/R21/C22 | Near the drivers, away from OUT and the charge pump |
| nFAULT and nSLEEP | R22 and R23 at 10 kohm | nFAULT pulled to 3.3 V and brought to TP3. MOTOR_EN defaults to LOW |

**PowerPAD:** KiCad pad 17 must be connected to GND and soldered. Local footprint PWP0016J has 16 pads 1.50 × 0.45 mm on 0.65 mm pitch. PowerPAD copper is 3.40 × 5.00 mm, mask opening 2.46 × 3.55 mm. Apertures match the TI example for a 0.125 mm stencil. Assemble this IC with paste and reflow so the pad under the package is soldered. Add thermal vias and a GND pour during routing. For vias under paste, agree fill or tenting with the fabricator according to the TI drawing.

[DRV8874 schematic](../../boards/revisions/2.1/Schematic_Mini_sumo_rp2040_DRV8874.json) · [Footprint](../../MiniSumo_Motor.pretty/HTSSOP-16-1EP_TI_PWP0016J.kicad_mod) · [TI board and stencil drawing](../datasheets/TI-DRV8874-datasheet.pdf#page=40)

## Common checks before soldering

1. Check pin-1 marking on the ICs, polarity of C11/C13/C14, and J3 connector contacts. C14 is Panasonic 470 uF 25 V in the new package; J3 is JST VH 3.96 mm.
2. Clear old paste-aperture defects from the PCB snapshot by using standard footprints for resistors and ceramics. For the chosen board, check mask and paste in Gerber, outline closure, and DRC.
3. Start bench checks from a current-limited source with motors disconnected. Check 5 V, 3.3 V, 6 V, MOTOR_EN state, and absence of battery voltage on VMOT. For DRV8874, check VREF near 1.5 V. Then connect motors and measure current at start and reverse.

Footprint pinouts for **20 TA6586 positions** and **24 DRV8874 positions** were checked against both schematic files. The custom DRV8874 footprint loaded and exported in KiCad 10.0.9. Board check with placement and routing is still pending.
