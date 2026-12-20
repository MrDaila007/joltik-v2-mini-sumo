---
date: 2026-12-20
type: decision
area: pcb
status: accepted
tags:
  - decision
---

# Rev 2.1 battery monitor

## Requirement

The owner approved including total battery voltage and signed input current telemetry on both Rev 2.1 variants. The RP2040 can use the measurements to log dips, detect sustained low battery voltage and manage motor commands. The monitor sees the whole pack through XT30. Individual cell voltages remain unavailable on that connector.

## Proposed circuit

Use TI INA238 with the 3.3 V logic supply and the existing OLED I²C bus. Check the firmware pin mapping and assign a distinct device address. Place a 2 mΩ current-sense resistor in the positive battery feed immediately upstream of the split to the motor bridges and the 5 V regulator. Run Kelvin sense traces from the shunt pads. Candidate shunt is Ohmite PCS2512FR0020ET, 2512, 1%, 2 W at the specified rating conditions. Retain the GP26 divider as an independent pack voltage reading. [TI INA238](https://www.ti.com/product/INA238), [Ohmite PCS series](https://www.ohmite.com/res-pcs/).

## Calculated headroom

At the ±40.96 mV ADC setting and 2 mΩ nominal resistance, the signed measurement range is ±20.48 A. The ±163.84 mV setting is available if pulse measurements require a wider ADC range. Values below are nominal calculations.

| Current | Shunt drop | Shunt dissipation |
| --- | ---: | ---: |
| 5 A | 10 mV | 0.05 W |
| 10 A | 20 mV | 0.20 W |
| 15 A | 30 mV | 0.45 W |
| 20 A | 40 mV | 0.80 W |

The measurement range does not specify the allowable PCB current. Verify shunt temperature and surge behavior, copper, connector, return path, and the actual start, stall and reversal currents. Firmware should handle brief droops separately from a low-battery condition. Fast protection and motor current limits remain separate from telemetry through I²C.

## Links

- Daily: [[daily/2026-12-20]]
- [Rev 2.1 projects](../../PCB/boards/revisions/2.1/README.md)
