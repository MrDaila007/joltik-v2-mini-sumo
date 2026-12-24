---
date: 2026-12-24
type: change
area: firmware
status: accepted
tags:
  - change
---

# Firmware round-4 fixes, start and tactic inputs

## Why

Round-4 reviews: [[../PCB/reports/review/2026-12-24-fw4-codex|Codex]], [[../PCB/reports/review/2026-12-24-fw4-opus56|Opus 5.6]]. Follows [[2026-12-24-firmware-r3-fixes]].

## Files

- `FIRMWARE/JoltikV2_sumo_firmware/JoltikV2_sumo_firmware.ino`
- `FIRMWARE/joltik_v2_zephyr/` (`src/`, tests, Kconfig, board overlay, docs, README)
- `PCB/fab/selfbuild/make_checklists.py`, both checklists, their hashes in `PCB/fab/README.md`

## Result

| Input | Match build, no module | Match build, level module | Bench build |
|---|---|---|---|
| RC5 0x07 `stop_cmd + 1` | start at once | ignored | as the match build of the same wiring |
| RC5 0x07 `stop_cmd` | final stop | final stop | same |
| RC5 0x0B | one clean frame, even command >= 4, programs | ignored | same |
| KEY1 short / any press while running | next tactic / stop | next tactic / stop | same |
| KEY1 held 1 s | nothing | nothing | start, 5 s countdown |
| KEY3 (GP4) | nothing | do not use | start, 5 s countdown (no module) |
| Module on GP4 | - | active starts, inactive stops | same |

- A truncated NEC frame no longer consumes the first edge of the next RC5 frame. NEC leader space is 3.5 ms to below 5 ms.
- A timing error inside an RC5 frame drops the frame; no resync until 5 ms of silence.
- A level active at boot or within the first 500 ms never starts the robot (the module can power up later than the MCU).
- Active-high builds enable the internal pull-down.
- NEC short space accepted from 200 us. Zephyr IR timing survives the 32-bit cycle counter wrap.
- Programming: two long cyan flashes. Failed flash write: fast magenta blinking.
- OLED: Arduino refreshes it only while waiting. Zephyr has an SSD1306 128x32 node on I2C1 and shows tactic and state while waiting (`CONFIG_JOLTIK_DISPLAY`).
- Deliberate deviation from the reference module: no resume after a reset or brownout. Recorded in `pinout.md`, the Arduino header and the checklists.

- Correction after `f26a0c6`: the two-frame programming rule is removed. The referee remote sends the programming frame exactly once per press, so that rule rejected it. One clean frame with an even command >= 4 programs; a noise frame on 0x0B that passes this filter can still reprogram the robot.

## Verification

Zephyr 4.4 (`/media/user/D/Misc/zephyrproject-v4.4`, SDK 1.0.0).

- `native_sim/native/64` (passed / skipped, 0 failed): default 90/1, active-high 90/1, level active-low 87/4, level active-high 87/4, GP9 sensor 85/1, bench 90/1. The new tests failed on the previous code first.
- `rp2040_zero` builds: default, level active-low, level active-high, bench, display, GP9 sensor, IR off. Level without polarity fails on `BUILD_ASSERT`.
- Arduino (`waveshare_rp2040_zero`): default 60328 B, level active-low 60408 B, level active-high 60408 B, bench 62544 B, debug 62056 B, GP9 sensor 60376 B. Level without polarity and `START_ACTIVE_LOW=2` fail with `#error`.
- Arduino `USE_DISPLAY`: compiled only against a stub `GyverOLED.h` (library not installed).
- Opus 5.6 edge harness, copied to a scratch directory and updated to the current sketch: all RC5 and NEC code sweeps 0 failures in both decoders; a truncated NEC followed by one RC5 STOP, 3303 cases, 0 failures; random noise at address 0x0B fell from 44 to 28 per 10^6 bursts (single frames; only even commands >= 4 program).

## Not tested

Nothing on hardware. `main.c` and the Arduino sketch logic (protocol, waiting loop) have no unit tests.

## Open

- A 400 us glitch inside a START frame can still decode as STOP (925 of 242000 glitched frames): the timing is valid and RC5 has no checksum.
- From the Codex review, not in this round: NEC selection reopens after a module or bench stop; a KEY1 press inside a blocking tactic is handled late (Arduino may miss it); bench shell motor commands bypass the stop owner.

## Links

- Daily: [[daily/2026-12-24]]
