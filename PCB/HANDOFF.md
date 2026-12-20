# PCB handoff for Joltik v2 Mini Sumo Rev 2.1

## Task

On the user's command, continue routing two board variants of the sumo robot. The goal is fast sensor response and stable motor operation at start, reverse, and stall against an opponent. Keep the original outline of about 80 × 38 mm and the mounting holes. The user allowed four copper layers and a review of resistor and capacitor values.

## Working files

The project root on the current machine is `/home/danila/Documents/joltik-v2-mini-sumo`. Working files are in `PCB/`. Commit `b533d6f` with both variants was pushed to `origin/main`.

| Variant | KiCad 10 project | EasyEDA Standard schematic | Prepared board nets |
| --- | --- | --- | --- |
| TA6586 | [Project](boards/TA6586/MiniSumo_TA6586.kicad_pro) | [Schematic](boards/TA6586/MiniSumo_TA6586.json) | [nets.json](boards/TA6586/nets.json) |
| DRV8874 | [Project](boards/DRV8874/MiniSumo_DRV8874.kicad_pro) | [Schematic](boards/DRV8874/MiniSumo_DRV8874.json) | [nets.json](boards/DRV8874/nets.json) |

- [PCB README](README.md) has board links, the original version, and commands for DSN export and DRC. Local libraries are connected with relative paths.
- [Datasheets, BOM, calculations, and the EasyEDA revision archives](docs/README.md) are in `PCB/docs/`. BOM and cost comparison were prepared before the last placement. Before ordering, check them against the current files in `boards/`.
- The unbuilt [Rev 2 board](boards/revisions/2/BackupProjects_danilae007_personal_0_20261219.kicad_pcb) was used as the mechanical reference for the variants. The owner has a fabricated Rev 1 board. [Rev 1 EasyEDA archive](boards/revisions/1/EasyEDA-rev1-fabricated-2026-12-19.zip). Local file `CAD/Joltik2.0 Assembly.sc` was outside the PCB commit.

## Current state

- Both four-layer variants have a placement baseline. Rev 2.1 schematics now use battery-only power, INA237 telemetry, and the AP63205 5 V buck. Placement and copper still show the former J3/J4 inputs and must be updated in `JOLTIK-44` / `JOLTIK-45`. [Schematic check](reports/review/rev21-schematic-check.md).
- After the transfer both boards opened in KiCad 10, DSN exported successfully, and library paths were checked.
- The last placement DRC showed 0 geometry errors. TA6586 had 52 warnings and 148 unrouted connections; DRV8874 had 47 and 154. Warnings cover silkscreen, text height, and footprint mismatches with libraries. Local reports are in `.work/`. Final routing DRC and schematic-to-board net checks are still pending.

## Hardware decisions

- MCU — Waveshare RP2040-Zero. Five Cytron MAKER-OBJECT sensors connect by wire. Sensors have active-low outputs with internal pull-up. Current schematics include input buffers. JP1 selects 3.3 V or 5 V for the center sensor. Set 5 V for MAKER-OBJECT because of its 4.5–5.5 V supply range. The 3.3 V option is for a compatible sensor. Keep the TSOP receiver RC filter. Use 0805-size hand-soldered SMD jumper footprints for JP1 (three pads) and JP2 (two pads). [Solder jumper decision](../journal/decisions/2026-12-20-rev21-solder-jumpers.md).
- Battery — LiPo HV 2S–3S through XT30, the sole external power input for normal operation. Feed both motor drivers directly from the battery rail and generate 5 V for logic and sensors on the main PCB. Remove J3 and J4 from the revised schematic and PCB. Qualify the battery, drivers and motors together for startup, stall, reversal and braking. Check regulator operation at minimum battery voltage and VBAT ADC margin at the maximum intended battery voltage. [Battery-only power decision](../journal/decisions/2026-12-20-rev21-battery-only-power.md).
- Motors — 2 × Pololu 50:1 Micro Metal Gearmotor HPCB 6 V. The datasheet gives about 1.5 A per motor at 6 V. Recalculate the common feed and protection for battery-fed bridges. The 3 A total at 6 V is a comparison point, with maximum battery-fed current and allowable full-charge motor operation still unverified.
- Buttons — use SMD tactile switches for KEY1 (KEY0) and KEY3 (START) where actuator height and chassis access permit. [Button decision](../journal/decisions/2026-12-20-rev21-smd-buttons.md).
- **TA6586** — budget option with two DIP-8 packages and SN74LV4T125 for four control signals from 3.3 V to 5 V. Check bridge input state at RP2040 start and reset.
- **DRV8874** — two DRV8874PWPR with direct control from RP2040. Keep short charge-pump support, GND under thermal pads, and access to test points. The calculated current-limit setpoint of about 1.5 A per channel needs a bench check.
- Both variants use GP27 as `MOTOR_EN`. Before motion tests, check control and pinout against firmware. For DRV8874, account for the delay leaving nSLEEP.

## Previous routing attempt

The user paused routing. Freerouting 2.0.1 was stopped. TA6586 left an empty SES; DRV8874 has no finished SES. The `--router.optimizer.enabled=false` key was rejected, and `-mp 30` did not limit pass count in that attempt.

Local `.history/motor-routing/` holds the JAR, logs, and draft scripts, including net-group rules and layer settings from the previous run. Old DSN files still have previous absolute paths. When resuming, export a fresh DSN from the working board using [README](README.md). Before launch, check the installed router limits and give each attempt its own output directory. Import autorouting into a copy and check it in KiCad.

## Continuation criteria

- [x] Review the battery-only power architecture, verify component ratings, and update both schematics. Placement update is still pending.
- [ ] Check actual body and connector plug clearances on both sides after replacing J3/J4 and JP1/JP2. Increase spacing in the tight areas. [Baseline placement clearance](reports/review/2026-12-20-rev21-placement-clearance.md).
- [ ] Check the revised EasyEDA nets against both boards, including power, polarity, VBAT, JP1, USB, and motor enable.
- [ ] Route power paths and short driver decoupling loops. Keep a continuous reference ground under logic and sensor traces, check motor-current return, and check heat spreading.
- [ ] Finish routing both variants in the original outline. Refill zones, check for unrouted connections, run final DRC, and review warnings.
- [ ] Check BOM and assembly instructions against the final boards. After assembly, check power, reset, and motor enable, current and sag at start, stall, and reverse, then sensor response delay.
