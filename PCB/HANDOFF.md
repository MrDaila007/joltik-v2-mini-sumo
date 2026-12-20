# PCB handoff for Joltik v2 Mini Sumo

## Task

On the user's command, continue routing two board variants of the sumo robot. The goal is fast sensor response and stable motor operation at start, reverse, and stall against an opponent. Keep the original outline of about 80 × 38 mm and the mounting holes. The user allowed four copper layers and a review of resistor and capacitor values.

## Working files

The project root on the current machine is `/home/danila/Documents/joltik-v2-mini-sumo`. Working files are in `PCB/`. Commit `b533d6f` with both variants was pushed to `origin/main`.

| Variant | KiCad 10 project | EasyEDA Standard schematic | Prepared board nets |
| --- | --- | --- | --- |
| TA6586 | [Project](boards/TA6586/MiniSumo_TA6586.kicad_pro) | [Schematic](boards/TA6586/MiniSumo_TA6586.json) | [nets.json](boards/TA6586/nets.json) |
| DRV8874 | [Project](boards/DRV8874/MiniSumo_DRV8874.kicad_pro) | [Schematic](boards/DRV8874/MiniSumo_DRV8874.json) | [nets.json](boards/DRV8874/nets.json) |

- [PCB README](README.md) has board links, the original version, and commands for DSN export and DRC. Local libraries are connected with relative paths.
- [Datasheets, BOM, calculations, and the original EasyEDA archive](docs/README.md) are in `PCB/docs/`. BOM and cost comparison were prepared before the last placement. Before ordering, check them against the current files in `boards/`.
- [Original board](BackupProjects_danilae007_personal_0_20261219.kicad_pcb) is the mechanical reference. Local file `CAD/Joltik2.0 Assembly.sc` was outside the PCB commit.

## Current state

- Two four-layer boards with placement and matching EasyEDA schematics are prepared. Copper still needs to be routed.
- After the transfer both boards opened in KiCad 10, DSN exported successfully, and library paths were checked.
- The last placement DRC showed 0 geometry errors. TA6586 had 52 warnings and 148 unrouted connections; DRV8874 had 47 and 154. Warnings cover silkscreen, text height, and footprint mismatches with libraries. Local reports are in `.work/`. Final routing DRC and schematic-to-board net checks are still pending.

## Hardware decisions

- MCU — Waveshare RP2040-Zero. Five Cytron MAKER-OBJECT sensors connect by wire. Sensors have active-low outputs with internal pull-up. Current schematics include input buffers. JP1 selects 3.3 V or 5 V for the center sensor. Set 5 V for MAKER-OBJECT because of its 4.5–5.5 V supply range. The 3.3 V option is for a compatible sensor. Keep the TSOP receiver RC filter and the USB power-isolation jumper.
- Battery — LiPo HV 2S–3S. Current schematics have separate inputs for regulated 5 V logic and 6 V motors, with common ground. J3 is the 6 V input. When choosing the source, check sag at start, operation from a discharged 2S pack, and voltage rise during braking. Check the VBAT divider on the current schematic at the 3S LiHV maximum. Physical values on the original board are unknown.
- Motors — 2 × Pololu 50:1 Micro Metal Gearmotor HPCB 6 V. Datasheet stall current is about 1.5 A per motor at 6 V. Combined 3 A is the starting estimate for stalling both motors. For conductors, connectors, and the source, account for reverse transients and heating at stall.
- **TA6586** — budget option with two DIP-8 packages and SN74LV4T125 for four control signals from 3.3 V to 5 V. Check bridge input state at RP2040 start and reset.
- **DRV8874** — two DRV8874PWPR with direct control from RP2040. Keep short charge-pump support, GND under thermal pads, and access to test points. The calculated current-limit setpoint of about 1.5 A per channel needs a bench check.
- Both variants use GP27 as `MOTOR_EN`. Before motion tests, check control and pinout against firmware. For DRV8874, account for the delay leaving nSLEEP.

## Previous routing attempt

The user paused routing. Freerouting 2.0.1 was stopped. TA6586 left an empty SES; DRV8874 has no finished SES. The `--router.optimizer.enabled=false` key was rejected, and `-mp 30` did not limit pass count in that attempt.

Local `.history/motor-routing/` holds the JAR, logs, and draft scripts, including net-group rules and layer settings from the previous run. Old DSN files still have previous absolute paths. When resuming, export a fresh DSN from the working board using [README](README.md). Before launch, check the installed router limits and give each attempt its own output directory. Import autorouting into a copy and check it in KiCad.

## Continuation criteria

- [ ] Check nets of the two current EasyEDA schematics against board pads, including polarity and connector numbering, VBAT, JP1, USB, and motor enable.
- [ ] Route power paths and short driver decoupling loops. Keep a continuous reference ground under logic and sensor traces, check motor-current return, and check heat spreading.
- [ ] Finish routing both variants in the original outline. Refill zones, check for unrouted connections, run final DRC, and review warnings.
- [ ] Check BOM and assembly instructions against the final boards. After assembly, check power, reset, and motor enable, current and sag at start, stall, and reverse, then sensor response delay.
