# Rev 2.1 schematic check (`JOLTIK-41`)

20 December 2026. Both working variants now have updated EasyEDA Standard schematics, regenerated `nets.json`, and native KiCad 10 schematics. Copper and placement were not edited.

Generator: [`PCB/scripts/gen_rev21_schematic.py`](../../scripts/gen_rev21_schematic.py). Architecture and BOM: [schematic delta](../../docs/review/rev21-schematic-delta-bom.md), [architecture lock](../../../journal/decisions/2026-12-20-rev21-architecture-lock.md).

## Files

| Variant | EasyEDA | nets.json | KiCad schematic | Symbol library |
| --- | --- | --- | --- | --- |
| TA6586 | [MiniSumo_TA6586.json](../../boards/TA6586/MiniSumo_TA6586.json) | [nets.json](../../boards/TA6586/nets.json) | [MiniSumo_TA6586.kicad_sch](../../boards/TA6586/MiniSumo_TA6586.kicad_sch) | [MiniSumo.kicad_sym](../../boards/TA6586/MiniSumo.kicad_sym) |
| DRV8874 | [MiniSumo_DRV8874.json](../../boards/DRV8874/MiniSumo_DRV8874.json) | [nets.json](../../boards/DRV8874/nets.json) | [MiniSumo_DRV8874.kicad_sch](../../boards/DRV8874/MiniSumo_DRV8874.kicad_sch) | [MiniSumo.kicad_sym](../../boards/DRV8874/MiniSumo.kicad_sym) |

## Checks

| Gate | TA6586 | DRV8874 |
| --- | --- | --- |
| EasyEDA pin-net vs designed netlist | 75 parts, 244 pins, 49 nets, match | 80 parts, 256 pins, 53 nets, match |
| KiCad 10.0.9 ERC | 0 errors, 0 warnings | 0 errors, 0 warnings |
| KiCad XML netlist vs `design.json` | 244/244 pins, 0 mismatches | 256/256 pins, 0 mismatches |
| DNP in KiCad netlist | `R9`, `R10` | `R9`, `R10`, `D1` |
| PCB copper / placement | unchanged (`17:11:46`) | unchanged (`17:11:46`) |

ERC reports: [TA6586](../erc/MiniSumo_TA6586_rev21.erc.json), [DRV8874](../erc/MiniSumo_DRV8874_rev21.erc.json).

Project ERC still ignores `single_global_label`, `four_way_junction`, `simulation_model_issue`, and `footprint_filter`. Those ignores were already in the saved `.kicad_pro` files.

`kicad-cli sch export netlist` still prints `schematic has annotation errors`. The inherited references `TSOP`, `XT30U`, `3.3V_SEN`, `5V_SEN`, and `START_MODULE` do not end in a number. They were kept so the later schematic-to-PCB update can match the existing board designators.

## Applied Rev 2.1 connections

Confirmed on both variants from `nets.json` and the KiCad netlist:

- `J3` and `J4` removed. No `VCC` or `VMOT_6V` nets remain.
- `XT30U:1` = `BAT_IN`. `R4` shunt is `BAT_IN`–`BAT_SYS`. `C15` stays on `BAT_IN`. `C11`, `C13`, `C14` sit on `BAT_SYS`.
- `U19` INA237: `A1`/`A0`/`GND` to `GND`, `VS` to `3.3V`, `VBUS` to `BAT_IN`, `IN+`/`IN-` through `R5`/`R6` `10 Ω`, `ALERT` unconnected, I²C on `SDA`/`SCL`.
- `U18` AP63205: `FB` to `+5V`, `EN` and `VIN` to `BAT_SYS`, `SW` to `SW_BUCK`, `BST` to `BST_BUCK`. `C34` is `BST_BUCK`–`SW_BUCK`. No `CFF`.
- `R1` `39 kΩ` from `BAT_IN` to `VBAT_RAW`. `U24` TS5A3167: `NC`=`VBAT_RAW`, `COM`=`VBAT`, `IN`=`GND`, `VCC`=`3.3V`.
- `U15` pins `2`/`3`/`4` = `SDA`/`SCL`/`START`. `DP0` `SDA`/`SCL` follow that remap. `START_MODULE:3` and `KEY3` are on `START`.
- `KEY1`/`KEY3` are 2-pin: signal and `GND`.
- `R9`/`R10` `4.7 kΩ` I²C pull-ups are DNP.
- DRV8874 `D1` `SMBJ15A` is DNP across `BAT_SYS`–`GND`, cathode on `BAT_SYS`.

Pin functions for the new ICs follow the local datasheets: AP63205 DS41326, INA237 SBOSA20A, TS5A3167 SCDS187B.

## Open items before placement (`JOLTIK-44` / `JOLTIK-45`)

These do not block the schematic net checks. They do block a clean schematic-to-PCB update:

- `KEY1`/`KEY3` KiCad footprints are empty. EasyEDA package is `KEY-SMD_L4.0-W3.0-LS4.9-1` for `C49234124`. No matching KiCad land pattern was assigned.
- `L1` uses provisional `Inductor_SMD:L_APV_ANR4020`. The `PNR4020-4R7M` land pattern is unverified.
- `U19` KiCad footprint is `Package_SO:TSSOP-10_3x3mm_P0.5mm`. EasyEDA/JLCPCB name is `VSSOP-10`. Confirm the TI DGS land pattern before placement.
- `JP1`/`JP2` schematic footprints are KiCad open solder jumpers. Exact 0805 pad geometry is still pending.
- Schematic `R1`/`R3` footprints are `0603` per the BOM. The saved boards still have `1206`.
- Saved boards still have `J3`/`J4`, through-hole buttons, header jumpers, and the previous power nets. Schematic-to-PCB parity is expected to fail until placement is updated.
- TA6586 3S active shunt clamp was not drawn. `SMBJ15A` does not protect the `15 V` abs-max bridge.

## Not checked

- Schematic-to-PCB parity, DRC, and copper current.
- Bench measurements.
- Firmware pin map (`JOLTIK-52`–`JOLTIK-60` remain queued).
