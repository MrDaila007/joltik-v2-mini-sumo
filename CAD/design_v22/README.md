# Joltik V2.2 design pack

Date: 2026-12-24. Branch `rev2.2`, model state at commit `d6babd4`. Units: mm.
Assembly frame: base plate bounding-box minimum = (0,0,0), +X width, +Y rear, +Z up.
These are copies and exports for viewing. Edit the sources, not this folder.

**Status: test-fit prototype, not production-ready** ([top cover report](../reports/2026-12-22-top-v22-report.md),
[sensors and ballast report](../reports/2026-12-22-v22-sensors-ballast.md)).

Source paths below are relative to `CAD/cad/solidcraft/`.

## 01_assembly

| File | Content | Source |
| --- | --- | --- |
| `joltik_v22_assembly_DRV8874.step` | Full robot, DRV8874 board | `assembly_v22/build_v22_assembly.py` |
| `joltik_v22_assembly_TA6586.step` | Same, TA6586 board | same command list with the TA6586 board STEP |

Both include `board_module_proxies` (simplified boxes for the plug-in modules and tall parts, shown translucent).

**Not modelled, so not in the assembly:** motors, gears, battery, side and line sensors, flag servos and flags,
screws, wires, start module.

## 02_printed_parts (FDM, PETG)

Each part has STEP and STL.

| Part | Qty | Source | Notes |
| --- | ---: | --- | --- |
| `main_chassis` | 1 | `chassis_v22/main_chassis.sc` | STL has 3 non-manifold edges; check the slicer preview |
| `top_deck` | 1 | `top_cover_v22/top_deck.sc` | Replaces the steel top plate; stiffness not verified |
| `electronics_cover` | 1 | `top_cover_v22/electronics_cover.sc` | Print upside down; small supports may be needed |
| `charger_port` | 1 | `chassis_v22/charger_port.sc` | Option B |
| `logo_backing` | 1 | `chassis_v22/logo_backing.sc` | |
| `joltik_logo` | 1 | `joltik_logo/joltik_logo.sc` | 0.5 mm floor and bridges; check the slicer preview. Lettering still reads "JOLTIK 2.0" |
| `motor_bracket` | 2 | `motor_bracket/motor_bracket.sc` | |
| `servo_mount` | 1 | `servo_mount/servo_mount.sc` | |

## 03_other_parts (metal, cast, purchased)

| Part | Qty | Material / process | Source |
| --- | ---: | --- | --- |
| `base_plate` | 1 | Steel, 3 mm sheet | `base_plate/base_plate.sc` |
| `front_plate` | 1 | Steel, 1 mm sheet | `front_plate/front_plate.sc` |
| `side_panel` | 2 | Steel, 1 mm sheet | `side_panel/side_panel.sc` |
| `weight_boost` | 2 | Steel, 10 mm | `weight_boost/weight_boost.sc` |
| `wheel_disc` | 2 | Aluminium, CNC turned | `wheel_disc/wheel_disc.sc` |
| `tire` | 2 | Silicone | `tire/tire.sc` |
| `ballast_floor`, `ballast_block` | 1 each | Flat steel or tungsten; quantity of ballast depends on weighing | `ballast_v22/` |
| `weight_shim` | 2 | Same, 4 mm | `ballast_v22/weight_shim.sc` |
| `front_sensors.step` | 1 | Purchased (two sensors), model only | `assembly_v22/make_front_sensors.py` |
| `board_module_proxies` | - | Envelopes only, do not make | `assembly_v22/board_proxies.sc` |

## 04_pcb

`kicad-cli pcb export step --no-dnp --subst-models` from `PCB/boards/{DRV8874,TA6586}/`.
Seven 3D models are missing from both board STEPs: TSOP, 3.3V_SEN, 5V_SEN, START_MODULE, U13 (HC-06)
(`EASYEDA_MODELS` files are not in the repository), KEY1 and KEY3 (library model not installed).

## 05_renders

PNG views of the assembly (DRV8874 unless the name says TA6586), with and without the cover, and of both boards.
`pcb_*_silkscreen_{top,bottom}.png` are KiCad renders with the final silkscreen (logo moved out from under SW1); the board STEPs carry no silkscreen.

## Not in this pack

`CAD/SolidWorks/`, `CAD/STEP/`, `CAD/STL/`, `CAD/CUT/` (original archive, V2.0), `Joltik2.0 Assembly.sc`,
and the pre-v2.2 `main_chassis`, `top_plate`, `charger_port` and `logo_backing` models are obsolete for V2.2.
`CAD/CUT/` has not been checked against the v2.2 metal parts.
