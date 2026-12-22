# Rev 2.2 power switch: schematic and layout (2026-12-22)

Status: implemented on both boards. Not independently reviewed, not built. Panel, Gerbers, BOM/CPL and quote package were NOT regenerated and are stale.

## Changes (both variants)

- New: SW1 (L-KLS7-SS04-12F23-EG4, TOP, THT), Q2 AO4447A, R31 470k, R32 47k, R33 1k, C40 100 nF, C41 4.7 uF (all BOTTOM). All carry Assembly=HAND. `fab/make_assembly.py` unchanged: bottom and THT parts already go to the hand list (checked by reading the code, script not run).
- XT30U pin 1 is now `BAT_RAW`; new nets `PWR_G`, `SW_ON`, `SW_OFF`. Schematic generator: `scripts/gen_rev22_schematic.py`.
- Footprint: pins drill 1.2 (pad 1.7 x 2.0), frame legs slot 1.8 x 2.1 (pad 2.2 x 2.5, ring 0.2), legs unnumbered = unconnected (grounded legs gave starved thermals).
- Positions (mm): SW1 pin 2 (177.9, 113.8); Q2 (174.3, 117.35); C41 (179.6, 117.2), R31 (181.4), R33 (182.95), R32 (184.5); C40 (182.43, 113.55).
- TP10 moved to (173.5, 105.2). DRV8874: D1 moved to (181.95, 105.2), across the shunt's `BAT_SYS` side (the doc's +0.25/+1.5 move collided with Q2).
- TA6586: SDA and START rerouted around the switch corner (bottom-edge runs partly on new paths, under the switch frame on F.Cu).
- Silk: ON (left, towards motors) / OFF (right). `BAT` text removed (sat on SW1 pins; XT30 +/- remain). C40, C41, R31-R33 refs hidden; DRV8874/TA6586 carry a bottom-silk value legend (see PNG).

## ERC / DRC

ERC: 0 errors, 0 warnings on both. DRC (`--severity-all --schematic-parity --all-track-errors --refill-zones`): 0 errors, 0 unconnected, 0 parity on both. `.kicad_pro` unchanged. Warnings:

| Type | TA6586 | DRV8874 |
|---|---|---|
| lib_footprint_mismatch | 9 | 9 |
| silk_over_copper | 10 | 10 |
| silk_overlap | 5 | 3 |

JSON in `reports/drc/rev22-pwrsw-*.json`, ERC in `reports/erc/rev22-pwrsw-*.rpt`. Silk warnings are mostly the logo, JOLTIK text and XT30 outline under/over SW1 pads; the fab clips silk on pads. Logo and JOLTIK are hidden under the switch body.

## Power path

| Segment | Copper (measured fill/track width, mm) | Vias 0.8/0.4 |
|---|---|---|
| `BAT_RAW`, XT30+ to Q2 source | B.Cu only; 5.4 at the XT30, neck 1.75 (sum of gaps between pin pads, about 2 mm long), 6.8 at Q2 | none |
| `BAT_IN`, Q2 drain to R4 | In2 (17 um) 2.95 to 4.6 (DRV8874 1.6 at y 114.5, about 1 mm long) + B.Cu 0.6 to 2.7 + F.Cu 0 to 2.6 | TA6586 11 (5 drain, 6 at R4), DRV8874 15 (4 drain, 4 at R4, others elsewhere) |

Equivalent 35 um width at the narrowest sections is about 2.0 to 2.3 mm, BELOW the 2.6 mm target, over 1 to 3 mm length. IPC-2221 estimate: acceptable at 6.6 A stall (roughly 25 to 30 C rise if it were long); measure on the first board. INA237 sense taps, R4/R5/R6 and motor copper not moved. New copper keeps >= 1.0 mm from motor copper (BAT_IN sense track at y 117.6 is 0.7 mm, same line as before). In2 `BAT_SYS` pour is cut back under the new `BAT_IN` pour.

## Mechanical

- Right frame-leg pad edge is 2.60 mm from the mounting-hole centre (183.61, 109.75), 1.1 mm from the 3.0 mm hole edge. An M3 head (about 2.75 to 3.0 mm radius) overlaps the pad by 0.15 to 0.4 mm if it sits on the top side. The leg is unconnected, so no short, but check seating; frame body edge is about 3.3 mm from the hole centre.
- Knob overhangs the bottom edge about 3 mm. Solder SW1 after depanelling.

## Images

`reports/review/img/rev22-pwrsw-{TA6586,DRV8874}-{top,bottom}.png`

## Open issues

1. Switch holes are from an unverified drawing; ON direction assumes common connects to the pin on the knob side: check with a meter.
2. Metal frame sits on solder mask over F.Cu signal tracks (TA6586 START/SDA): add Kapton under the switch.
3. No teardrops on the new tracks and vias (teardrops on removed tracks were deleted).
4. `BAT_RAW` is not in the Power net class (`.kicad_pro` left unchanged).
5. Some vias at R4/D1 partly overlap pads: watch solder wicking when hand soldering.
6. Panel, fab outputs, checklist and independent verification still to do.
