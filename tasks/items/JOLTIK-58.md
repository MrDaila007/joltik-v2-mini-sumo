---
key: JOLTIK-58
title: Add VBAT ADC0 (GP26) readout with 39k/10k divider scaling
status: todo
priority: medium
due_date: 
parent_key: 
labels: Firmware
updated_at: 2026-12-20T15:36:51.697Z
---

# JOLTIK-58: Add VBAT ADC0 (GP26) readout with 39k/10k divider scaling

- Status: `todo`
- Priority: `medium`
- Labels: Firmware
- Parent: (none)
- Due: (none)

## Description

Add independent pack voltage reading on `GP26` (`ADC0`) matching the Rev 2.1 `39 kΩ / 10 kΩ` divider (ratio `10/49`, `2.663 V` nom at `13.05 V`) behind `TS5A3167DBVR` isolation.

## Requirements
- Configure `adc` channel 0 in devicetree.
- Fix `sensors.c` `adc_read_channel()` which currently discards `adc_raw_to_millivolts_dt()` result.
- Expose scaled pack voltage in mV via shell and cross-check against `INA237` `VBUS`.

## Sources
- `PCB/docs/review/rev21-schematic-delta-bom.md`
- `FIRMWARE/joltik_v2_zephyr/src/sensors.c`
- `journal/plans/2026-12-20-rev21-firmware-rework.md`

## Subtasks

(none)

## Comments

### 2026-12-20T15:36:51.697Z · system · agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)

Status changed to Todo by agent (793b17eb-d3a6-4e8d-9a2d-ad04915a6a9c)
