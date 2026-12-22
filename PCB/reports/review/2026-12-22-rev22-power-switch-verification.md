# Rev 2.2 power switch: independent verification (2026-12-22)

Scope: commit f534c6d against 1e927e5, both boards. The design was not edited. Scratch work: `PCB/.work/verify_pwrsw/`. Nothing is built or measured; resistances are computed, temperatures are estimates.

Verdict: the switch circuit and both board layouts have no electrical blocker. The panel must not be ordered as it is. Fix or accept the should-fix items before hand assembly.

## Blockers

**B1. Panel: the outer board edges are fused to the rails (older than this change).**
`PCB/panel/MiniSumo_panel.kicad_pcb` has no Edge.Cuts line, mouse bite or V-cut between x 3 and 77 mm at either rail junction (panel y 0 and 78.1 in pcbnew coordinates). Only 3 mm end stubs exist; mouse bites are only on the two edges of the middle 2 mm gap. `panel_fix_outline.py` deletes the 74 mm lines. The TA6586 sensor edge and the DRV8874 switch edge could only be separated by sawing. Fix in `panelize.py` (gap plus tabs to each rail), then regenerate. The panel is also stale: it predates the switch.

## Should fix

**S1. Hand assembly: the switch passives cannot be identified on the board.**
R31, R32, R33, C40, C41 have hidden references; the only legend is 36 to 40 mm away (`SW: R32 47k ...`) and maps references that are printed nowhere near the pads. R31 and R32 swapped gives |Vgs| = 12.6 x 47/517 = 1.15 V, at the threshold (1.2 to 2.2 V): Q2 is off or partly on and can overheat under load. Print the values or references next to the parts, or add an assembly drawing to the hand list.

**S2. DRV8874: D1 was moved next to the mounting hole (bottom side).**
D1 at (181.95, 105.2): D_SMB body edge is about 2.75 mm from the hole centre (183.61, 109.75), courtyard edge 2.3 mm, body about 2.3 mm tall. An M3 hex standoff (5.5 AF, corner radius 3.18) or a 6 mm round standoff under the board would press on it. Check against the chassis mounting, or move D1. (Computed from footprint dimensions.)

**S3. Metal frame over live vias and next to live pads.**
Under the SW1 body on F.Cu: four `BAT_IN` vias (x 173.55, y 115.5 to 118.2), `PWR_G`, `SW_ON`, `SW_OFF` vias and, on TA6586, `START` tracks. Tenting is on (front and back), so no exposed copper except SW1's own pads; mask and a tented via are still not insulation under a metal part. On the bottom, the soldered frame-leg pads (unconnected) are 0.25 mm from C40 and 0.34 mm from Q2 pad 8 (`BAT_IN`); SW1 pin 3 is 0.21 mm from C40. A solder bridge there puts battery voltage on the frame. Put Kapton under the switch, solder C40 and Q2 first, check the frame for continuity to `BAT_IN` and GND.

**S4. Switch drawing is unverified on a sample.**
I read the KLS PDF: 13 wide, 6.7 deep, 5.7 high, pins 0.8 x 0.4 at 3.0 pitch, 5.9 behind the front face, legs 0.4 thick. Footprint agrees. Leg depth position and leg width are not dimensioned. The drawing's contact schematic shows a sliding contact (middle = common) but does not tie knob position to pins unambiguously. ON at the left (knob left closes pins 2-1 = `SW_ON`) follows the usual same-side action of slide switches. Before ordering: check fit of one sample and ring out the ON position.

**S5. Mounting hole against the right frame leg.**
Assumption: M3 pan or socket head 5.5 to 5.7 mm (r 2.75 to 2.85). The leg pad edge is 2.60 mm from the hole centre, so the head overlaps it by 0.15 to 0.25 mm; the switch body (3.25 mm) is clear. A 7 mm washer (r 3.5) hits pad and body. The pad has no net, so no short by itself, but the screw can seat on the solder fillet, and see S3. Use no washer, trim and flatten the leg joint, or move the switch or screw.

## Notes

### ERC, DRC, fab rules (re-run by me)
- ERC 0 violations on both (kicad-cli also warns "schematic has annotation errors": references without numbers such as XT30U, TSOP).
- DRC with parity and zone refill: 0 errors, 0 unconnected, 0 parity on both. Warnings TA6586 24 (10 silk_over_copper, 9 lib_footprint_mismatch, 5 silk_overlap), DRV8874 22 (10, 9, 3).
- Changed area, by script: track width min 0.15 (DRV8874, rule 0.15) / 0.2; via annular ring 0.2, drill 0.3; hole to hole min 0.50 (rule 0.45); copper to edge min 0.83 (rule 0.7), SW1 pads 0.91.
- SW1 rings: pins 1.7x2.0 pad on 1.2 hole = 0.25 / 0.4; slots 2.2x2.5 on 1.8x2.1 = 0.20, exactly the minimum. The slot length/width ratio is 1.17; fabricators tend to prefer 2 or more for plated slots (from memory, not checked). A 2.1 round hole is a fallback if the order review objects.
- Mask web: F side at least 1.07. B side 0.21 (SW1.3 / C40.1) and 0.249 (SW1 leg / C40), slightly under the project's 0.25 rule, which is written for IC pads; above JLCPCB's 0.1.

### Circuit
- `BAT_RAW` has exactly XT30U.1, Q2.1-3, R31.2, R33.2, C41.2 on both boards. D1, R1, INA237 (U19.8 VBUS), R4 and all loads are on `BAT_IN` / `BAT_SYS` behind Q2. No bypass found.
- Q2 S = 1-3, G = 4, D = 5-8 matches the AOS AO4447A datasheet; bottom-side pad order is correct.
- Gate network matches the design doc: pin 2 = `PWR_G`, pin 1 = 47k to GND (ON), pin 3 = 1k to source (OFF). ON Vgs = -11.45 V at 12.6 V (rating 20 V), -5.5 V at 2S empty 6.0 V.
- Soft-start script re-run: PASS, numbers as in the doc (peak 3.3 A at 12.6 V). Own-model simulation only; measure on the board. C41 loses capacitance under DC bias; the plug-in step stays below Vth even at half value (about 0.5 V).
- As documented: no current limit, no reverse protection, a slider resting mid-travel turns Q2 off very slowly (470k x 4.8 uF = 2.3 s), USB back-feed with JP2 bridged.

### Power path (2D resistance solve of the real filled copper, all layers, vias 18 um plating)
| | TA6586 at 6.6 A | DRV8874 at 3.3 A |
|---|---|---|
| `BAT_RAW`, XT30 to Q2 source, 20 C | 1.7 mOhm | 1.7 mOhm |
| `BAT_IN`, Q2 drain to R4, 20 C | 4.0 mOhm | 2.6 mOhm |
| Copper loss, hot (x1.25) | 0.31 W | 0.06 W |
| Highest via current | 2.0 A | 0.9 A |

- `BAT_RAW` neck: B.Cu only, two parts of 1.0 and 0.95 mm, about 1.5 mm long, between SW1 pins. IPC-2221 external as one 2 mm track: about 30 C rise at 6.6 A; less in practice because it is short. About 8 C at 3.3 A.
- `BAT_IN` narrowest (TA6586, y 113.5): B 0.9 mm (35 um) plus In2 3.4 mm (17 um). About 15 C with an IPC-2152 style assumption that inner behaves like outer. The old IPC-2221 inner formula gives much more (about 75 C for the inner part); stall is short, measure it.
- Vias 0.8/0.4: `BAT_IN` TA6586 has 4 at the drain and 6 near R4; at most 2.0 A each, about 13 C (estimate). `BAT_RAW` needs none.
- Q2 drain heat spreading is modest (B.Cu pour about 4 x 5 mm at the pins plus In2 through 4 vias). With RthJA 90 to 100 C/W (assumed) and 0.45 W: about 45 C rise at stall, about 11 C at 3.3 A.

### Other copper changes (the layout report does not quantify these)
| Path, mOhm at 20 C, old to new | TA6586 | DRV8874 |
|---|---|---|
| R4 to driver supply pin (`BAT_SYS`, In2 pour cut back) | U7 2.2 to 4.6, U6 3.0 to 3.9 | U7 2.8 to 4.0, U6 3.7 to 4.5 |
| XT30 GND to driver GND | +0.2 to 0.3 | +0.45 |

At 3.3 A per driver the worst addition is about 8 mV: acceptable. INA237 Kelvin taps and sense nets `INA_INP/INN`: no track change. "Motor copper not moved" is slightly wrong: on TA6586 the `U7_5` fills lost about 5 mm2 per layer (+0.04 mOhm, negligible).

### Silk and panel fit
- ON (x 169.85) and OFF (x 185.3) stay visible beside the fitted body; knob left = ON as placed. JOLTIK, logo and part of the XT30 outline are under the switch or on its pads.
- XT30 body to switch back is about 0.4 mm (nominal 10.2 x 5.2 body): check with the mating plug.
- Knob reaches y 123.7, 3.2 mm past the edge. TA6586 edge faces the 2 mm gap (tabs are at panel x 24-29 and 51-56, away from the switch); DRV8874 edge faces the bottom rail (B1). Fit SW1 after depanelling. SW1 and the bottom parts are hand parts, so factory placement is not affected.
- `BAT_RAW` is not in the Power net class; no effect on the current copper.

### Not checked
Real switch sample, chassis and XT30 plug fit in 3D, bench measurement, vendor SPICE model, SOA curve, regenerated Gerber/BOM/CPL (stale, as the author says).
