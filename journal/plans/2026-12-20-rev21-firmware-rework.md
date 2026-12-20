---
date: 2026-12-20
type: plan
area: firmware
status: accepted
tags:
  - plan
  - firmware
  - rev21
---

# Rev 2.1 firmware rework plan

## Objective

Track all firmware changes required to match the locked Rev 2.1 PCB architecture (`TA6586` and `DRV8874` variants) without editing firmware source code yet. Every task below mirrors a card on the Paseo Tasks board (`JOLTIK`, label `Firmware`).

## Scope

Target repository directory: `FIRMWARE/joltik_v2_zephyr/`. The owner accepted staying on Zephyr `v4.4.0` ([[decisions/2026-12-20-zephyr-vs-pico-sdk-evaluation]]). Firmware source code edits remain deferred until schematic update progress allows a coordinated firmware pass.

### Target Rev 2.1 pin map (both PCB variants)

| Interface | GPIO / Pin | Direction / Type | Notes |
| --- | --- | --- | --- |
| UART (optional BT) | `GP0` TX / `GP1` RX | UART | Unused for USB CDC console |
| Shared I²C1 | `GP2` SDA / `GP3` SCL | Hardware `I2C1` | `SSD1306` (`0x3C`/`0x3D`) + `INA237` (`0x40`) |
| `START` | `GP4` | Input, active-low | `START_MODULE:3` + `KEY3` → GND, `R8` `10 kΩ` pull-up |
| Left motor (`M2`) | `GP5` `BIN_L` / `GP6` `AIN_L` | PWM `2B` / `3A` | One-input PWM, other LOW; coast = `00` |
| Right motor (`M1`) | `GP7` `BIN_R` / `GP8` `AIN_R` | PWM `3B` / `4A` | One-input PWM, other LOW; coast = `00` |
| Opponent `FC` | `GP9` | Input, active-low | `U16` + `R16` `0 Ω`; **servo PWM removed** |
| Opponent `FR` | `GP10` | Input, active-low | Was read as `L` |
| Opponent `FL` | `GP11` | Input, active-low | Was read as `R` |
| Opponent `R` | `GP12` | Input, active-low | Was read as `FL` |
| Opponent `L` | `GP13` | Input, active-low | Was read as `FR` |
| IR receiver | `GP14` | Input, active-low | `TSOP` RC5 with `100 Ω / 1 µF` supply filter |
| `KEY1` button | `GP15` | Input, active-low | External `R2` `10 kΩ` pull-up, switch → GND |
| WS2812 LED | `GP16` | PIO LED strip | Single RGB pixel |
| `VBAT` monitor | `GP26` (`ADC0`) | Analog input | `39 kΩ / 10 kΩ` divider behind `TS5A3167DBVR` |
| `MOTOR_EN` | `GP27` | Output, active-high | `Q1`/`MOTOR_OE_N` (`TA6586`) or `nSLEEP` (`DRV8874`) |
| Line `R` / `L` | `GP28` (`ADC2`) / `GP29` (`ADC3`) | Analog inputs | Edge sensors |

## Task list (synced with Paseo Tasks `JOLTIK`)

| Key | Priority | Status | Task | Key acceptance criteria |
| --- | --- | --- | --- | --- |
| `JOLTIK-52` | high | todo | Add `GP27` `MOTOR_EN` sequencing and safe disabled defaults | Disabled on boot, reset, fault, stop, and programming; `DRV8874` ≥1 ms wake delay after `nSLEEP` at `3.3 V`; `TA6586` rail/ramp qualification |
| `JOLTIK-53` | high | todo | Fix H-bridge `drive()` truth table, reversal dwell, and PWM frequency | Eliminate `(1, PWM)` braking bug; one-input PWM + other LOW; explicit neutral/coast dwell on reversal; move off 50 Hz servo rate (e.g., 20 kHz) |
| `JOLTIK-54` | high | todo | Remap opponent sensors `GP10–GP13` and add center sensor `FC` (`GP9`) | `GP10=FR`, `GP11=FL`, `GP12=R`, `GP13=L`, `GP9=FC`; update `sensors.c/h`, `combat.c`, `display.c`, `shell_cmds.c`, and overlay |
| `JOLTIK-55` | high | todo | Remove `GP9` servo PWM output conflict | Remove/gate `servo_node`, `PWM_4B_P9`, `servo_init()`, and `cmd_servo` so MCU never drives against `U16` (`R16` `0 Ω`) |
| `JOLTIK-56` | high | todo | Fix `KEY1` polarity, wire `GP4` `START`, and make countdown abortable | `KEY1` (`GP15`) `GPIO_ACTIVE_LOW`; `GP4` active-low `START` arbitration with `KEY1`/`KEY3`/RC5; stop aborts 5 s countdown immediately and clears `MOTOR_EN` |
| `JOLTIK-57` | medium | todo | Enable hardware `I²C1` (`GP2`/`GP3`) for `SSD1306` OLED and `INA237` (`0x40`) | Enable `i2c1`, add `ssd1306` and `ti,ina237` (`2 mΩ` shunt), call `display_init()` with absent-OLED tolerance, non-blocking error recovery, shell/OLED telemetry |
| `JOLTIK-58` | medium | todo | Add `VBAT` `ADC0` (`GP26`) readout with `39k/10k` divider scaling | Configure `ADC0`; fix `sensors.c` discarding `adc_raw_to_millivolts_dt()`; apply `4.9×` divider scale; cross-check against `INA237` `VBUS` |
| `JOLTIK-59` | medium | todo | Align Zephyr v4.4 toolchain paths after the accepted RTOS decision | Owner accepted Zephyr `v4.4.0`; align `west.yml`, `Makefile`, `README.md`, and `docs/pinout.md` when firmware work starts |
| `JOLTIK-60` | medium | todo | Update firmware unit tests and run Rev 2.1 bring-up checks | Update `tests/` (`native_sim`) for new pins, two-input PWM, `MOTOR_EN`, `FC`, `ADC0`, `START`; bench-verify `M2=L`/`M1=R`, scope resets/faults, TSOP under load, and `I²C1` waveforms (coordinate with `JOLTIK-51`) |

## Execution order

1. Keep the accepted Zephyr `v4.4.0` target; align toolchain paths in `JOLTIK-59` when firmware edits begin.
2. Land motion-safety and pin-conflict fixes first (`JOLTIK-52`, `JOLTIK-53`, `JOLTIK-54`, `JOLTIK-55`, `JOLTIK-56`).
3. Add telemetry and display (`JOLTIK-57`, `JOLTIK-58`).
4. Update unit tests and execute bench bring-up alongside `JOLTIK-51` (`JOLTIK-60`).

## Acceptance

- Clean build (including display-enabled build) fails loudly at compile time if required devicetree nodes are missing.
- All unit tests pass after pin/truth-table/button updates.
- Bench sign-off recorded on both `TA6586` and `DRV8874` variants per [Interface verification](../../PCB/reports/review/rev21-interface-verification.md).

## Links

- Daily: [[daily/2026-12-20]]
- RTOS evaluation: [[decisions/2026-12-20-zephyr-vs-pico-sdk-evaluation]]
- Architecture lock: [[decisions/2026-12-20-rev21-architecture-lock]]
- [Interface verification](../../PCB/reports/review/rev21-interface-verification.md)
- [Schematic delta and verified BOM](../../PCB/docs/review/rev21-schematic-delta-bom.md)
