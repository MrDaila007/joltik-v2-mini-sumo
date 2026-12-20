---
key: JOLTIK-59
title: Align Zephyr v4.4 toolchain paths after the accepted RTOS decision
status: todo
priority: medium
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T16:39:08.342Z
---

# JOLTIK-59: Align Zephyr v4.4 toolchain paths after the accepted RTOS decision

- Status: `todo`
- Priority: `medium`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Close the RTOS decision gate documented in `journal/decisions/2026-12-20-zephyr-vs-pico-sdk-evaluation.md` and align the build files with the installed host toolchain.

## Current drift
- `FIRMWARE/joltik_v2_zephyr/west.yml` pins `v4.3.0` and `Makefile` hardcodes `~/SDK/zephyrproject-v4.3` + `zephyr-sdk-0.17.0` (missing).
- Host has `/home/danila/zephyrproject-v4.4` (`4.4.0`) and `/home/danila/zephyr-sdk-1.0.0`.
- `~/pico-sdk` is not installed; `arm-none-eabi-gcc` is not on `PATH`.

## Acceptance
- Owner accepts staying on Zephyr v4.4 or requests a `pico-sdk` migration.
- If staying on Zephyr: update `west.yml`, `Makefile`, `README.md`, and `docs/pinout.md` so `make`, `make display`, and `make test` work out of the box.

## Sources
- `journal/decisions/2026-12-20-zephyr-vs-pico-sdk-evaluation.md`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

(none)
