# Rev 2.2 flag servo on GP9: independent verification (2026-12-23)

Reviewed: commit c07667d against c07667d~1, both boards. No design file was edited. Scratch scripts and raw reports are in `PCB/.work/verify-servo/` (DRC/ERC JSON, netlists, `geo*.py`, renders).

## Verdict

No design blockers. The board copper and netlist can go to fabrication once the should-fix items are decided. The existing fab packages in `PCB/fab/` predate the change and must be re-exported before any order.

## ERC and DRC (own runs)

| Board | ERC | DRC errors | Unconnected | Parity | lib_footprint_mismatch | silk_overlap | silk_over_copper |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TA6586 | 0 | 0 | 0 | 0 | 9 | 5 | 10 |
| DRV8874 | 0 | 0 | 0 | 0 | 9 | 3 | 10 |

Counts equal the stated baseline; no warning names a servo item. `kicad-cli` netlist export prints "schematic has annotation errors", also for the pre-change schematics (pre-existing, not investigated).

## Blockers

None.

## Should-fix

### S1. R16 fitted with servo firmware shorts two outputs

- Netlist: `Net_R16_2` = U15.9 (GP9), R16.2, R34.1; R16.1 goes to U16.4 (buffer output) through 0R, with no series resistance.
- Both firmwares default to servo (`JoltikV2_sumo_firmware.ino` line 520 `plow.attach`, Zephyr `Kconfig` default `JOLTIK_GP9_SERVO`, Makefile `GP9 ?= servo`).
- R16 is listed unconditionally in `PCB/fab/selfbuild/checklist_*.md` and in the hand-solder lists. A board built from the list and flashed with defaults has GP9 fighting U16.
- Fix: in the checklists and hand-solder note state "servo: fit R34, J_SERVO1, J_SERVO2, leave R16 open; centre sensor: fit R16, leave R34 open". Leaving R34 open in sensor mode also removes the SERVO_SIG stub (up to 150 mm) from the sensor input.

### S2. Silk legend does not show the J_SERVO1 pin order

`GVS` is rotated 90 degrees to the pin row, so it does not say which end is G. The square pad (pin 1, GND) is hidden once the header is soldered. Mark G or S at the matching end. The header is not keyed; a reversed servo plug puts SIG on GND and keeps V+ in the middle, which is harmless.

### S3. Fab outputs are stale (pre-order gate)

Gerbers, zips, BOM/CPL and hand lists do not contain J_SERVO1, J_SERVO2, R34 or the rerouted copper. Re-export and re-run `check_assembly.py`.

## Notes, per check item

### Schematic (item 2): pass

- `SERVO_V` has two nodes only, J_SERVO1.2 and J_SERVO2.1. Isolated from every board rail.
- With R16 fitted and the header unused, R34 ends on an open pin: nothing drives against it. With R16 open, U16.4 reaches TP9 only, not GP9.
- J_SERVO1 is 1 GND, 2 V+, 3 SIG at 2.54 mm: standard servo order. J_SERVO2 is 1 V+ (x 111.48), 2 GND (x 108.94); silk `-+` follows that order, though it sits to the right of the header and not over the pins.
- Decision record matches the schematic. It does not say R34 is open in sensor mode (S1).
- J_SERVO2 has no reverse or over-current protection. Reversed, with a BEC sharing the robot battery ground, it shorts the BEC and reverses the servo supply. Mark the plug.
- Fault case only: if V+ touches SIG, about 7 mA (6 V) to 14 mA (8.4 V) flows through R34 into the GP9 clamp. RP2040 is not 5 V tolerant; calculated, not tested.
- R16 open leaves U16 input `SEN_FC` with no pull resistor when no sensor is plugged (netlist: J 5V_SEN.15 and U16.2 only). Pre-existing.

### Changed copper (item 3): pass

- Added and removed items match the layout report (TA6586 82/18, DRV8874 77/7 tracks and vias). No motor or battery track was changed.
- U17.7: 0.15 mm, about 1.5 mm long, to its own via at (135.6, 99.3), connected to the planes (0 unconnected after refill). About 5 mOhm, about 1 nH (estimate). Meets the 0.15 mm minimum in `fabrication-rules.md` and the project rules; below the 0.2 mm default.
- Removed stitching vias near the headers are offset by the THT ground pads; GND connectivity is complete.
- SERVO_V neck: 0.34 mm on F.Cu and B.Cu, about 3.5 mm, between U13 pads 2 and 3. **Estimate (IPC-2221 external, 1 oz):** about 1.1 A per layer at 10 K rise, 1.5 A at 20 K, so about 2.2 A / 3.0 A for both; about 2.5 mOhm, 5 mV at 2 A. Adequate for a 1 to 2 A peak. Not measured. A solder bridge from the U13 RX pad to this neck would need damaged mask; inspect after soldering.
- DRV8874 SERVO_SIG: 150.4 mm (29.6 F.Cu, 120.8 B.Cu). On B.Cu it runs about 21 mm at 0.3 to 0.6 mm from motor output pours (M_L_2 17 mm, M_L_1 4 mm), 25 mm beside START (gap 0.23 mm) and 10 mm beside AIN_R (0.25 mm). **Estimate:** under 1 pF to a motor pour gives under about 0.2 V spikes into about 400 Ohm, below a servo input threshold. Stackup height and edge rate are assumed. Scope SERVO_SIG and START with motors running under PWM.

### Mechanical (item 4): pass with tight fits

- Copper-to-edge passes DRC (0.7 mm); J_SERVO1 pads are about 1.06 mm from the lower edge.
- U13 row (y 116.16) is 2.66 mm from J_SERVO2 and 2.41 mm from J_SERVO1. A 2.5 mm socket on U13 plus 2.54 mm plug housings clear by about 0.1 mm at J_SERVO2 and touch or overlap by about 0.1 mm at J_SERVO1. Dry-fit before relying on both at once. The HC-06 module body has no 3D model and was not checked; it is removed for matches.
- J_SERVO2 plug to screw head at (108.61, 109.75): about 0.2 mm with a 4.5 mm M2.5 head, zero with a 5 mm pan head or washer. Use a socket-head screw without washer. CAD specifies M2.5 x 10.
- TSOP courtyard is 2.4 mm from J_SERVO1; power switch is far away.
- THT joints of both headers are on the battery side, and J_SERVO2 pin 2 is near the chassis PCB boss (about 0.8 mm from lead centre to boss rim, from CAD coordinates). Trim flush.
- Hand soldering: courtyards pass DRC; solder J_SERVO2 and J_SERVO1 before or after the U13 socket with a fine tip.
- Cover: `build_v22.py` already starts `hc06_slot` at Y 49, so the "cover change needed" paragraph in the layout report is out of date. The `servo_headers` proxy in `board_proxies()` is still at the old position. Plug and cover height clearance not checked.
- HC-06 pin labels are now on F.Fab only; check TX/RX/GND/VCC order against this file or the schematic before plugging the module (1 TX, 2 RX, 3 GND, 4 3.3 V).

### Fab and assembly (item 5): pass

- Ran `PCB/fab/.work/dump.py`, `export pos` and `make_assembly_split.py` on scratch copies: both boards complete without assertion. J_SERVO1/2 and R34 are HAND, absent from JLCPCB BOM/CPL, present in the hand-solder list; R34 carries C23138.
- `check_assembly.py` excludes them by the same rules (THT, bottom side); it was read, not run on new panel outputs.
- Panel renaming gives R134 and `J_SERVO1_2` / `J_SERVO2_2`; no collision (from reading `panelize.py`, panel not rebuilt).
- J_SERVO headers have no MPN or LCSC: add them to the purchase list.

## Not checked

Live LCSC data for C23138, HC-06 module body, plug and cover heights, panel rebuild, firmware behaviour on hardware, any measurement.
