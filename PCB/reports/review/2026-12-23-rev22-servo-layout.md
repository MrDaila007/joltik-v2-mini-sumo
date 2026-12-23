# Rev 2.2 flag servo on GP9: layout record (2026-12-23)

Boards: [TA6586](../../boards/TA6586/MiniSumo_TA6586.kicad_pcb), [DRV8874](../../boards/DRV8874/MiniSumo_DRV8874.kicad_pcb). Decision: [journal note](../../../journal/decisions/2026-12-22-rev22-servo-gp9.md). Not independently verified; fab files not re-exported.

## Placement (KiCad coordinates, mm; same on both boards unless noted)

| Part | Side | Position | Pins |
| --- | --- | --- | --- |
| J_SERVO1 | top, hand | pin 1 at 108.94, 118.57, row toward +X | GND, SERVO_V, SERVO_SIG (silk `GVS`) |
| J_SERVO2 | top, hand | pin 1 at 111.48, 113.50, row toward -X | SERVO_V, GND (silk `- +`, minus on the left) |
| R34 | bottom, hand | TA6586 135.4, 97.3; DRV8874 130.7, 91.7 | GP9 node to SERVO_SIG |

Plug envelope of J_SERVO1 is at least 6 mm from the TSOP centre, outside the 9 mm cover window and the 10.8 mm guard.

**Cover change needed (CAD not edited):** in `CAD/cad/solidcraft/top_cover_v22/build_v22.py`, `hc06_slot` starts at robot Y 52; J_SERVO2 spans robot X 82.4..87.5, Y 49.7..52.3, so start the slot at Y 49. J_SERVO1 (X 79.9..87.5, Y 54.8..57.3) is inside the union of the existing HC-06 and servo slots. Robot frame: X = 195.15 - x, Y = y - 62.5.

## Copper

- SERVO_V: 1.2 mm on F.Cu and B.Cu in parallel; necks to 0.34 mm on each layer for about 3.5 mm between HC-06 header (U13) pads 2 and 3. About 1 A per layer at 2 A peak (estimate, not measured).
- Servo ground: the THT GND pads connect to the GND planes through thermals.
- SERVO_SIG: 0.2 mm. TA6586 47 mm, 6 vias. **DRV8874 150 mm, 4 vias** (goes along the top edge, down beside the motor area and back along the bottom edge).
- Signals were routed with a scripted grid router (`PCB/.work/servo/v2/apply.py`, not committed). No motor, battery or rail copper was moved.

## Changes to existing items

- TA6586: RX and TX re-routed near the new headers (they ran under the pads). GND: 5 vias and 8 track segments removed, 6 vias and 11 segments added (U17.7 now has its own via at 135.6, 99.3; this escape is 0.15 mm wide).
- DRV8874: TX and BIN_R re-routed near the headers. GND: 2 vias and 1 segment removed, 2 vias and 2 segments added.
- Both: HC-06 pin labels (RX, TX, GND, VCC) moved from F.Silkscreen to F.Fab, they were under J_SERVO1.
- New footprints: silkscreen outlines removed (no room), 3D model names fixed, 1x02 courtyard made symmetric.

## DRC

`kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors --refill-zones`. Reports: [TA6586](../drc/rev22-servo-TA6586.json), [DRV8874](../drc/rev22-servo-DRV8874.json).

| Board | Errors | Unconnected | Parity | lib_footprint_mismatch | silk_overlap | silk_over_copper |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TA6586 | 0 | 0 | 0 | 9 | 5 | 10 |
| DRV8874 | 0 | 0 | 0 | 9 | 3 | 10 |

Warning counts equal the pre-servo baseline.

## Renders

![TA6586 top](2026-12-23-rev22-servo-TA6586-top.png)
![TA6586 bottom](2026-12-23-rev22-servo-TA6586-bottom.png)
![DRV8874 top](2026-12-23-rev22-servo-DRV8874-top.png)
![DRV8874 bottom](2026-12-23-rev22-servo-DRV8874-bottom.png)

## Open risks

1. HC-06 module (plugged into U13) may collide with a plug on J_SERVO2 or J_SERVO1. Module body position is not checked.
2. Tight margins: J_SERVO1 courtyard is at the HC-06 header courtyard and the rounded board corner; J_SERVO2 plug is about 0.1 mm from the assumed M2.5 screw head at the left hole.
3. THT leads of both headers sit over the battery side: trim to 1.5 mm and keep the Kapton layer.
4. DRV8874 SERVO_SIG is long and runs near motor copper; check the PWM with a scope while the motors run.
5. Fit R16 (front-centre sensor) or use the servo, never both. Firmware must be built for the matching GP9 option.
6. Neither header is keyed. A reversed supply on J_SERVO2 reaches the servo (no protection on SERVO_V).
