---
date: 2026-12-24
type: change
area: firmware
status: accepted
tags:
  - change
---

# Firmware fixes for the round-2 review

## Why

Round-2 reviews: [[../PCB/reports/review/2026-12-24-r2-codex|Codex]], [[../PCB/reports/review/2026-12-24-r2-opus55|Opus 5.5]], [[../PCB/reports/review/2026-12-24-r2-opus56|Opus 5.6]]. Closes the open items of [[2026-12-24-firmware-r1-fixes]] on start countdown and restarts.

## Files

- `FIRMWARE/JoltikV2_sumo_firmware/JoltikV2_sumo_firmware.ino`
- `FIRMWARE/joltik_v2_zephyr/` (Kconfig, `src/` with new `remote.c`, tests, docs)
- `README.md`

## Result

- IR and level-module starts move at once. Button and KEY3 starts keep the 5 s countdown. The first start and restarts behave the same.
- RC5: one address only (`RC5_ADDRESS` / `CONFIG_JOLTIK_RC5_ADDRESS`, default -1 = latch the first one received). START = 16 (VOL+), STOP = 12 (standby), no toggle. Tactics stay on 1-4.
- Level start mode fails the build without an explicit polarity. Zephyr: `START_ACTIVE_LOW` / `START_ACTIVE_HIGH` is now a choice, so active-high is `CONFIG_JOLTIK_START_ACTIVE_HIGH=y` (not `START_ACTIVE_LOW=n`). Preferred module: active-low / open-collector, because R8 pulls START up and a lost wire on an active-high module reads as start.
- Motor state has one owner. Arduino: core 1 sets flags; core 0 drives motors, MOTOR_EN and the LED, and a 1 ms core-0 timer drops MOTOR_EN during `delay()`. Zephyr: the main thread owns them; IR thread and module timer latch a stop that also interrupts `motors_sleep()`. The IR thread now has a higher priority than main.
- Zephyr `CONFIG_JOLTIK_BENCH` (default off) gates shell `motor drive` / `motor stop`, the `servo` command and the boot servo move.

## Verification

- Arduino (`waveshare_rp2040_zero`): default 61380 B, GP9 sensor 59236 B, level + active-low 61460 B, level + active-high 61468 B, fixed address + debug 62996 B. All build. Level without `START_ACTIVE_LOW` fails with the `#error`.
- Zephyr `native_sim/native/64`: default, active-high, level active-low, level active-high, fixed address 5: 72/72 each; GP9 sensor 67/67.
- Zephyr `rp2040_zero`: default, level active-low, level active-high, GP9 sensor and bench build. Level without polarity fails on the `BUILD_ASSERT`.

## Not tested

- Nothing on hardware: no real remote, start module or motors; stop latency not measured.
- `main.c`, the shell and the Arduino sketch have no unit tests. The tests cover `remote.c`, the stop latch in `motors.c` and the start input.

## Open

- The Arduino match build still centres the flag servo at boot (only Zephyr was gated).
- The build checklists in `PCB/fab/selfbuild/` still call active-low "default"; level mode now needs it set explicitly.
- Zephyr's default shell still includes `devmem`, which can write any register.
- Delays in tactics and backoff still run out after a stop, with the drivers disabled; a new start in that time is ignored.

## Links

- Daily: [[daily/2026-12-24]]
