---
date: 2026-12-24
type: change
area: firmware
status: accepted
tags:
  - change
---

# Firmware fixes for the round-1 review blockers

## Why

Round-1 reviews ([[../PCB/reports/review/2026-12-24-r1-opus55|Opus 5.5]], [[../PCB/reports/review/2026-12-24-r1-opus56|Opus 5.6]]) found that neither firmware matched the Rev 2.2 boards. Pins were checked again against netlists exported from both `PCB/boards/*/MiniSumo_*.kicad_sch`.

## Files

- `FIRMWARE/JoltikV2_sumo_firmware/JoltikV2_sumo_firmware.ino`
- `FIRMWARE/joltik_v2_zephyr/` (overlay, Kconfig, `src/`, tests, `docs/pinout.md`)

## Result

- MOTOR_EN (GP27): low at boot; high only after `drive(0,0)` plus 2 ms, after the countdown or a restart; low on button stop and IR stop. Zephyr shell `motor drive` enables, `motor stop` disables.
- Opponent sensors: GP10 = FR, GP11 = FL, GP12 = R, GP13 = L, still active-low.
- Zephyr button: `GPIO_ACTIVE_LOW | GPIO_PULL_UP`. The Arduino setting was already correct.
- Start input GP4: edge from idle to active starts, beside button and IR. `START_ACTIVE_LOW` (Arduino) / `CONFIG_JOLTIK_START_ACTIVE_LOW` (Zephyr), default active-low for KEY3. Set it to 0/n for an active-high module and do not press KEY3 while the module drives high.
- Arduino IR: command 12 now leaves both wait loops; core 1 only sets flags and drops MOTOR_EN, core 0 does the rest. Before, core 1 ran the whole stop loop.
- IR command 12 (both): repeats within 500 ms are ignored, so a held key cannot start and then stop.
- Stop-loop LED blink is non-blocking, so button and start input are polled often.
- Arduino OLED: uses `Wire1` on GP2/GP3. `Wire` is I2C0 and cannot use GP2/GP3 (`Wire.setSDA(2)` would panic).
- Zephyr: `spi0` disabled (board default pins include GP3, GP4, GP6); `i2c1` moved from GP22/23 to GP2/3.

## Pins checked (both firmwares against both netlists)

GP4 START, GP5/6 left motor, GP7/8 right motor, GP9 servo or centre sensor, GP10-13 opponent sensors, GP14 TSOP, GP15 KEY0, GP27 MOTOR_EN, GP28 LINE_R, GP29 LINE_L, GP2/3 I2C. GP16 is the RP2040-Zero onboard WS2812. GP26 VBAT, GP0/1 HC-06: not used by either firmware.

## Verification

- Arduino (`arduino-cli`, `waveshare_rp2040_zero`): default 61700 bytes, `-DGP9_CENTRE_SENSOR` 59556 bytes, both build. `-DUSE_DISPLAY` compiled only against a local GyverOLED stub (the library is not installed); the disassembly shows `Wire1`.
- Zephyr 4.4.0 / SDK 1.0.0, `native_sim/native/64`: default 66/66, GP9 sensor 61/61, `START_ACTIVE_LOW=n` 66/66 passed.
- Zephyr `rp2040_zero`: default and GP9 sensor build. Button flags, sensor, MOTOR_EN and START pins and disabled `spi0` read from the generated `zephyr.dts`.

## Not tested

- Nothing was run on hardware: motor enable and direction, sensor sides, KEY3 / module start, IR start and stop, OLED.
- `main.c`, `button.c`, shell and the whole Arduino sketch have no unit tests.

## Open

- All start sources keep the 5 s countdown. Check whether an IR or module start should move at once under [[../docs/rules/mini-sumo-10x10|the rules]].
- A start module going inactive does not stop the robot.
- The start module's supply voltage and output type are unverified.

## Links

- Daily: [[daily/2026-12-24]]

## Level-driven start module (follow-up)

Addresses the wired-stop gap in [[../PCB/reports/review/2026-12-24-r1-codex|the Codex review]] and the two start items under Open above.

- New compile option, off by default: `START_MODULE_LEVEL` (Arduino), `CONFIG_JOLTIK_START_MODULE_LEVEL` (Zephyr). Off: unchanged, momentary KEY3 edge start, release ignored.
- On: GP4 going active starts at once with no countdown; going inactive stops at any time, countdown included (MOTOR_EN low, `drive(0,0)`, back to the stop/wait state, new edge needed). 20 ms debounce on both edges. A level already active at boot does not start. A standard module also needs `START_ACTIVE_LOW=0` / `CONFIG_JOLTIK_START_ACTIVE_LOW=n`.
- Arduino polls on core 1 (same path as the IR stop). Zephyr polls from a 2 ms `k_timer`.
- Button, KEY3 (option off) and IR starts keep their countdown behaviour. [[../docs/rules/mini-sumo-10x10|The rules]] ("Start by the team's IR remote after the judge's verbal start") name no 5 s countdown; whether IR start should be immediate is an owner decision.
- The countdown loop now ends on any stop (also IR stop), instead of running to 5 s with the drivers off.

### Verification

- Arduino: default 61804 bytes; `-DSTART_MODULE_LEVEL=1 -DSTART_ACTIVE_LOW=0` 61900 bytes; `-DGP9_CENTRE_SENSOR` 59652 bytes. All build.
- Zephyr `native_sim/native/64`: default 67/67, `START_ACTIVE_LOW=n` 67/67, level (active-high) 67/67, level (active-low) 67/67, GP9 sensor 62/62.
- Zephyr `rp2040_zero`: default, level (active-high) and GP9 sensor build.

### Not tested

- Nothing on hardware; no real start module (voltage and output type still unverified).
- `main.c` (timer handler, countdown skip, stop paths) and the Arduino sketch have no unit tests; the tests cover only the debounce and edge reporting in `sensors.c`.

### Open

- Arduino restarts after a stop have no 5 s countdown for button or IR (older behaviour, unchanged); Zephyr restarts do.
- Delays inside tactics and backoff still run out after a stop, with the drivers disabled, before the wait state is entered; a new module edge during that time is ignored.
