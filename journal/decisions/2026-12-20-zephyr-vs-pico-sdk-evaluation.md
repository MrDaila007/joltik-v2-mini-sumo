---
date: 2026-12-20
type: decision
area: firmware
status: accepted
tags:
  - decision
  - firmware
  - rtos
---

# Zephyr RTOS vs Raspberry Pi Pico SDK (`pico-sdk`) evaluation

## Context

The owner noted an intent to possibly migrate Joltik V2 Mini Sumo firmware from Zephyr RTOS (`FIRMWARE/joltik_v2_zephyr/`) to Raspberry Pi Pico SDK (`pico-sdk`) and asked for an evidence-based recommendation before rewriting anything.

This evaluation is based on verified repository files and the live host toolchain as of 2026-12-20. No build benchmarks or runtime latency measurements were run for `pico-sdk` because it is not installed on this host.

## Current state (verified)

- **Codebase size (`FIRMWARE/joltik_v2_zephyr/`):**
  - Application (`src/*.c`, `src/*.h`): **1,641 lines** across 12 modules (`main.c`, `shell_cmds.c`, `rc5.c`, `sensors.c`, `combat.c`, `settings.c`, `motors.c`, `led.c`, `tactics.c`, `display.c`, `button.c`, `servo.c`).
  - Unit tests (`tests/src/*.c`): **1,016 lines** across 7 `ztest` suites (`native_sim`: 59 passed, 3 line-ADC skipped during `JOLTIK-43`).
  - Total: **2,657 lines** (compact and easy to reason about in either framework).
- **Zephyr subsystems currently used (`prj.conf`):**
  - `GPIO`, `PWM`, `ADC`, `LED_STRIP` (WS2812 via PIO)
  - `USB_DEVICE_STACK_NEXT` + `CDC_ACM` console
  - `SHELL` (interactive debug CLI over USB)
  - `LOG` (deferred logging, 2 KB buffer)
  - `FLASH` + `FLASH_MAP` + `NVS` + `SETTINGS` (64 KB partition at `0x1f0000`)
  - `INPUT` (`gpio-keys`, 50 ms debounce)
  - `BUILD_OUTPUT_UF2`
  - Upcoming Rev 2.1: **`ti,ina237` driver** (verified present in Zephyr v4.4 at `drivers/sensor/ti/ina2xx/ina237.c` with `dts/bindings/sensor/ti,ina237.yaml`) and `ssd1306` + `CHARACTER_FRAMEBUFFER`.
- **Host toolchain (verified):**
  - Installed: `/home/danila/zephyrproject-v4.4` (Zephyr **`4.4.0`**), `/home/danila/zephyr-sdk-1.0.0`, `/home/danila/.local/bin/west`, `/home/danila/.local/bin/cmake`, `/usr/bin/ninja`.
  - **Version drift bug in repo:** `west.yml` pins **`v4.3.0`** and `Makefile` hardcodes `$(HOME)/SDK/zephyrproject-v4.3` + `$(HOME)/SDK/zephyr-sdk-0.17.0` (paths do not exist).
  - **Not installed:** `~/pico-sdk` does not exist; `arm-none-eabi-gcc` is not on `PATH` (only `arm-zephyr-eabi` inside `zephyr-sdk-1.0.0`).
- **Known silent-failure trap already hit in Zephyr:** `CONFIG_JOLTIK_DISPLAY=y` built a UF2 with zero display driver sources because `rp2040_zero.overlay` had no `ssd1306` node (`JOLTIK-43`).

## Side-by-side comparison

| Criterion | Stay on Zephyr `v4.4.0` | Switch to `pico-sdk` |
| --- | --- | --- |
| **Immediate readiness** | Installed & builds UF2 today (after fixing `west.yml` / `Makefile` paths) | Requires installing `pico-sdk` + `arm-none-eabi-gcc` (or adapting CMake to Zephyr SDK) |
| **Rev 2.1 bring-up effort** | Fix 5 bugs + add `I2C1`/`INA237`/`SSD1306`/`ADC0` (all drivers already exist) | Full rewrite of 1.6k LOC + rebuild/vendor 7 subsystems + rewrite 1k LOC of tests |
| **USB shell & logging** | Built-in (`USB_DEVICE_STACK_NEXT`, `SHELL`, deferred `LOG`) | Must wire TinyUSB CDC + custom CLI parser + ring-buffer logging |
| **Persistent settings (flash)** | Built-in `NVS` + `SETTINGS` (wear-leveled, CRC, partition map) | Must implement custom flash sector storage + erase safety (`flash_safe_execute`) |
| **`INA237` (`0x40`)** | Native `ti,ina237` driver present in Zephyr v4.4 | Simple bare-metal I²C register driver (~100–200 LOC, easy to write, needs testing) |
| **`SSD1306` OLED** | Built-in driver + `CHARACTER_FRAMEBUFFER` (just add DTS node) | Must vendor/port a `pico-sdk` SSD1306 + font library |
| **WS2812 RGB LED** | Built-in PIO `LED_STRIP` | Standard `ws2812.pio` example (~25 lines, easy) |
| **Host unit tests** | **59 passing `ztest` tests** on `native_sim` already working | Must port to Unity/Catch2/CMake host build + write HAL stubs |
| **RP2040 ergonomics & simplicity** | Heavier: Devicetree + Kconfig + West + silent missing-node traps | Lighter: plain C/CMake, direct register/PIO/PWM slice API, familiar for Arduino background |
| **Real-time / dual-core control** | Cooperative/preemptive threads (`ir_tid`, workqueues); PWM slices easy to misconfigure via `pwm-leds` | Direct `multicore_launch_core1()`, direct PWM slice frequency/wrap/compare, zero RTOS jitter |
| **Build speed & binary size** | Larger image, slower pristine builds (Kconfig/DTS generation) | Smaller UF2, faster clean builds (unmeasured here; expected from bare-metal vs RTOS) |
| **Future MCU portability** | High (same app moves to STM32 / RP2350 / nRF / ESP32 with an overlay) | RP2040 / RP2350 only |

## Decision

**Accepted 2026-12-20:** stay on Zephyr `v4.4.0` through Rev 2.1 bring-up and competition stabilization. The owner accepted this recommendation. Firmware source edits remain deferred until the Rev 2.1 schematic work is underway; `JOLTIK-59` tracks the toolchain path alignment.

Reasoning:
1. **Minimize risk during Rev 2.1 hardware bring-up.** The PCB already introduces several first-time changes (`2S–3S LiHV` on `TA6586` with `0.95 V` headroom, `AP63205WU-7` buck, `INA237` + `2 mΩ` shunt, `TS5A3167DBVR` isolation, `I²C1` sharing). Rewriting firmware at the same time couples hardware faults and software regressions.
2. **Existing investment pays off immediately.** Fixing the motion-blocking bugs (`JOLTIK-52`–`56`) and wiring `I2C1`/`INA237`/`SSD1306`/`ADC0` (`JOLTIK-57`–`58`) reuses Zephyr's `NVS`, `SHELL`, `LOG`, `USB CDC`, `LED_STRIP`, `ti,ina237`, `ssd1306`, and **59 existing `native_sim` unit tests**.
3. **Neutralize Zephyr's biggest pain points cheaply:**
   - Update `west.yml` (`v4.4.0`) and `Makefile` (`~/zephyrproject-v4.4`, `~/zephyr-sdk-1.0.0`).
   - Add compile-time `BUILD_ASSERT` / `#if !DT_NODE_EXISTS(...) #error` checks so misconfigured DTS (like missing `ssd1306`) fails loudly instead of compiling silently.
   - Drive motor PWM directly with proper frequency (e.g., 20 kHz) and neutral dwell once `GP9` servo is removed.

## When switching to `pico-sdk` would be worth it

Re-open a `pico-sdk` migration **after** Rev 2.1 hardware passes bench bring-up (`JOLTIK-51` / `JOLTIK-60`) if any of the following happen:
1. Devicetree/Kconfig/Zephyr-version maintenance slows down day-to-day tuning more than maintaining ~150 lines of bare-metal drivers would.
2. Combat loop determinism or ISR jitter (e.g., RC5 + high-speed edge polling + OLED/I²C + USB shell) proves problematic under Zephyr.
3. The team decides to lock onto RP2040/RP2350 permanently and wants pure CMake + `core1` isolation without RTOS overhead.

If migrated later, the clean architecture is: keep `combat.c`, `tactics.c`, `rc5.c`, and state-machine logic as platform-independent C modules, and replace only the thin HAL (`motors`, `sensors`, `led`, `i2c`, `settings`, `cli`).

## Consequences

- Execute `JOLTIK-52`–`JOLTIK-60` in `FIRMWARE/joltik_v2_zephyr/`, starting with fixing `west.yml`/`Makefile` drift (`JOLTIK-59`) when firmware work begins.
- Revisit `pico-sdk` only after Rev 2.1 bench bring-up if Devicetree/Kconfig maintenance or RTOS jitter becomes a real blocker.

## Alternatives considered

1. **Immediate full rewrite to `pico-sdk`:** Rejected as default because it delays Rev 2.1 PCB bring-up and discards working `NVS`, `SHELL`, `USB`, `ti,ina237`, `WS2812`, and `native_sim` tests for an app that is only ~1.6k LOC.
2. **Return to Arduino (`JoltikV2_sumo_firmware.ino`):** Not recommended as primary firmware because it lacks unit tests, persistent settings structure, interactive shell, and structured concurrency, though it remains a quick smoke-test fallback.

## Links

- Daily: [[daily/2026-12-20]]
- Firmware rework plan: [[plans/2026-12-20-rev21-firmware-rework]]
- Architecture lock: [[decisions/2026-12-20-rev21-architecture-lock]]
- [Interface verification](../../PCB/reports/review/rev21-interface-verification.md)
- [Zephyr firmware README](../../FIRMWARE/joltik_v2_zephyr/README.md)
