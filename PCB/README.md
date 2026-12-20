# PCB Joltik v2 Mini Sumo

The working directory is `PCB/` in the Joltik v2 Mini Sumo repository. Open the `.kicad_pro` project file in KiCad 10. Schematics open separately in EasyEDA Standard.

| Variant | KiCad project | Board | Schematic |
| --- | --- | --- | --- |
| TA6586 | [Project](boards/TA6586/MiniSumo_TA6586.kicad_pro) | [Board](boards/TA6586/MiniSumo_TA6586.kicad_pcb) | [EasyEDA](boards/TA6586/MiniSumo_TA6586.json) |
| DRV8874 | [Project](boards/DRV8874/MiniSumo_DRV8874.kicad_pro) | [Board](boards/DRV8874/MiniSumo_DRV8874.kicad_pcb) | [EasyEDA](boards/DRV8874/MiniSumo_DRV8874.json) |

Both variants have four layers, an outline of about 80 × 38 mm, and the original mounting holes. Placement is saved; routing and final DRC are still pending. After EasyEDA schematic edits, check those nets against the KiCad board. Net lists used while preparing the boards sit next to the projects in `nets.json`.

- [Original board](BackupProjects_danilae007_personal_0_20261219.kicad_pcb) and [its KiCad project](BackupProjects_danilae007_personal_0_20261219.kicad_pro).
- [Documentation, datasheets, BOM, and reports](docs/README.md). Driver-selection notes still link to earlier variant schematics.
- [Local motor-node library](MiniSumo_Motor.pretty) and [imported footprints](BackupProjects_danilae007_personal_0_20261219-import-fps.pretty). Project tables find them through relative paths.

## Export for routing

Commands for KiCad Flatpak. Run them from the repository root. For DRV8874, substitute `DRV8874` for `TA6586`.

```bash
cd PCB
flatpak run --command=python3 org.kicad.KiCad "$PWD/tools/export_dsn.py" TA6586
```

The command saves the DSN in `.work/TA6586/`. Before starting Freerouting, check power-net widths and inner-layer assignment. Settings from the previous attempt, logs, and a local copy of Freerouting 2.0.1 are stored in `.history/motor-routing`. Git ignores `.history/` and `.work/`.

## PCB Designer Agent

The agent, skill, MCP, and script environment is described in [AGENTS.md](AGENTS.md) and [docs/environment.md](docs/environment.md).
Redeploy on another machine: [docs/tools-deploy.md](docs/tools-deploy.md).
Tool checks run in [smoke-test](smoke-test/README.md) and do not change boards in `boards/`.

## DRC

Run from the `PCB/` folder.

```bash
mkdir -p .work
flatpak run --command=kicad-cli org.kicad.KiCad pcb drc --format json \
  -o .work/TA6586.drc.json boards/TA6586/MiniSumo_TA6586.kicad_pcb
```
