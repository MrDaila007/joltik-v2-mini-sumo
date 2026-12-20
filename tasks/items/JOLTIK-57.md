---
key: JOLTIK-57
title: Enable hardware I2C1 (GP2/GP3) for SSD1306 OLED and INA237 (0x40)
status: todo
priority: medium
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T16:39:08.111Z
---

# JOLTIK-57: Enable hardware I2C1 (GP2/GP3) for SSD1306 OLED and INA237 (0x40)

- Status: `todo`
- Priority: `medium`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Enable hardware `I2C1` on `GP2` (`SDA`) and `GP3` (`SCL`) shared between the detachable `SSD1306` OLED (`0x3C`/`0x3D`) and `INA237AIDGSR` power monitor (`0x40`, `2 mΩ` shunt).

## Requirements
- Configure `i2c1` pinctrl and devicetree nodes for `ssd1306` and `ti,ina237` (native Zephyr driver in `drivers/sensor/ti/ina2xx/ina237.c`).
- Call `display_init()` from `main.c` when enabled; degrade gracefully if OLED is unplugged.
- Read pack voltage, current, and power from `INA237`; handle bus timeout/stall without stalling combat loop.
- Expose telemetry over USB shell and optional OLED screen; support configurable low-voltage warning/cutoff.

## Sources
- `PCB/docs/review/rev21-schematic-delta-bom.md`
- `PCB/reports/review/rev21-battery-telemetry-review.md`
- `journal/decisions/2026-12-20-rev21-architecture-lock.md`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

(none)
