---
date: 2026-12-24
type: change
area: firmware
status: accepted
tags:
  - change
---

# Firmware round-3 fixes, start module protocol and tactic remote

## Why

Round-3 reviews: [[../PCB/reports/review/2026-12-24-r3-codex|Codex]], [[../PCB/reports/review/2026-12-24-r3-opus55|Opus 5.5]], [[../PCB/reports/review/2026-12-24-r3-opus56|Opus 5.6]]. The owner then set the remote requirements: the robot-sumo start module protocol (<https://github.com/p1rse/robot-sumo-start-module>) on the onboard receiver, and a small NEC remote or KEY1 to select tactics before the start. Follows [[2026-12-24-firmware-r2-fixes]].

## Files

- `FIRMWARE/JoltikV2_sumo_firmware/JoltikV2_sumo_firmware.ino`
- `FIRMWARE/joltik_v2_zephyr/` (`src/`, tests, Kconfig, prj.conf, docs), `README.md`
- `PCB/fab/selfbuild/make_checklists.py`, checklists and their hashes in `PCB/fab/README.md`

## Behaviour

| Input | Waiting (before start) | Countdown / running | After referee STOP |
|---|---|---|---|
| RC5 0x0B, any command | store `stop_cmd = cmd & 0xFE`, double flash | store, stop, back to waiting | ignored |
| RC5 0x07, `stop_cmd + 1` | start at once (one per power-on or programming) | ignored | ignored |
| RC5 0x07, `stop_cmd` | stop, final | stop, final | ignored |
| Other RC5 address | ignored | ignored | ignored |
| NEC 0x00, keys 1-4 | tactic 1-4, LED flashes the number | ignored | ignored |
| KEY1 short / hold 1 s | next tactic / bench start with 5 s countdown | any press stops | ignored |
| Start module on the header (level mode) | active starts at once | inactive stops, back to waiting | ignored |

- `stop_cmd` defaults to 4 when storage is empty or invalid.
- After an accepted IR start the NEC remote stays ignored until programming or a power cycle, also after a KEY1 stop.
- The learn mode, `RC5_ADDRESS`, START 16 / STOP 12 and the RC5 tactic keys are gone.

## Other fixes

- STOP is no longer lost during start acceptance. The latch is cleared only at the top of each wait iteration, before the start is sampled; Zephyr clears latch and semaphore under one spinlock. A STOP that aborts a start or countdown skips the tactic.
- Zephyr RC5 decoding passed the logical pin level to a decoder that expects the raw level, so real frames did not decode. Fixed; a synthesized-frame test fails with the old argument.
- An RC5 frame is accepted only after 5 ms of silence and never inside an NEC frame, so NEC data cannot come out as a start or stop.
- KEY1 stops on the press (Zephyr no longer waits out the double-click window) and also cancels the countdown.
- Arduino: a failed stop-guard timer blinks red with MOTOR_EN low; the servo moves at boot only with `JOLTIK_BENCH`; `START_ACTIVE_LOW` other than 0 or 1 fails the build.
- Zephyr `CONFIG_JOLTIK_IR_REMOTE=n` builds without the IR thread and `rc5_init()`.

## External start module

The prebuilt module drives START push-pull, active-high. Use level mode with `START_ACTIVE_LOW=0` / `CONFIG_JOLTIK_START_ACTIVE_HIGH=y`, replace R8 with a 10k pull-down, do not use KEY3, and swap cable pins 1 and 3 (module 1=START, 2=GND, 3=VCC_IN; header 1=3V3, 2=GND, 3=START).

## Verification

- Zephyr `native_sim/native/64`: default, active-high, level active-low, level active-high 84/84 each; GP9 sensor 79/79.
- Zephyr `rp2040_zero`: default, level active-low, level active-high, GP9 sensor, bench, IR off and display build. Level without polarity fails on the `BUILD_ASSERT`.
- Arduino (`waveshare_rp2040_zero`, arduino-cli 1.3.0): default 60280 B, GP9 sensor 60328 B, level active-low 60360 B, level active-high 60368 B, debug 62008 B, bench 62424 B. Level without polarity and `START_ACTIVE_LOW=2` fail with `#error`.

## Not tested

- Nothing on hardware: neither remote, the start module, stop latency, flash storage on the board, motors.
- NEC key codes are assumed for the common 17-key remote. Check them in the `IR: NEC` log.
- `main.c` and the Arduino sketch (its IR decoder included) have no unit tests.
- Arduino `USE_DISPLAY` not built (GyverOLED missing); only the tactic number on it changed.

## Open

- Zephyr does not show the tactic on the OLED: `display.c` exists but nothing calls it and the board overlay has no SSD1306 node.
- A STOP in the middle of a tactic or backoff disables the drivers at once, but the remaining delays still run.
- The protocol state is not persisted: after a reset the robot waits for a new start (the reference module resumes).

## Links

- Daily: [[daily/2026-12-24]]
