---
name: pcb-codex-adapter
description: Adapt installed KiCad, SKiDL, layout, and review skills to this Codex/Grok workspace. Use when a skill mentions Claude Code, ~/.claude, claude mcp add, or a user-global skill path, and when choosing which PCB skill or MCP server should run a hardware task.
---

# PCB skill adapter for Codex and Grok

The vendor skills under `PCB/vendor/` are installed unchanged. This adapter is the project overlay.

## Local paths

- Workspace: `PCB/`
- Skills: `PCB/.agents/skills/` and repo-root `.agents/skills`
- KiCad: Flatpak `org.kicad.KiCad` 10.0.9
- `kicad-cli`: `PCB/tools/bin/kicad-cli`
- KiCad Python: `PCB/tools/bin/kicad-python`
- Project venv: `PCB/.venv`
- ngspice: `PCB/tools/bin/ngspice`
- Freerouting: `PCB/tools/freerouting/freerouting-2.0.1.jar`
- KiCad MCP: path in `.grok/config.toml` and `.codex/config.toml`. Redeploy steps are in `docs/tools-deploy.md`.

Source `PCB/scripts/pcb-env.sh` before running project tools.

## Replace Claude-only instructions

When a skill says any of the following, use the local equivalent:

| Skill text | Use here |
|---|---|
| `claude mcp add ...` | Project MCP is already in `.codex/config.toml` and `.grok/config.toml` |
| `~/.claude/skills` or `~/.codex/skills` | `PCB/.agents/skills/<skill>` |
| `mcp__pcbparts__jlc_search` | MCP tool `jlc_search` on server `pcbparts` |
| `/skidl-ee:new-circuit` | Skill `new-circuit` |
| Claude plugin agents from skidl-skills | Project agents in `.codex/agents/` and `.grok/agents/` |

Do not reinstall the KiCad MCP server. Do not start a second MCP that writes KiCad files.

## Skill priority

1. `pcb-design-workflow` for the end-to-end board procedure.
2. `pcb-schematic`, `pcb-placement`, `pcb-routing`, `pcb-verify`, `pcb-fab-export`, `kicad-mcp` for KiCad execution.
3. `pcb-layout-design` for placement checks, copper calculators, and Gerber netlist checks.
4. `power-pcb-design` for converters, motor drives, and other power stages. Its human gates stay in force unless the user waives them.
5. `kicad`, `spice`, `emc`, `datasheets`, `bom` for independent review.
6. `new-circuit`, `find-part`, `erc-rules`, `design-review` when the schematic is written in SKiDL.
7. Distributor skills only when the matching API credentials exist. Otherwise use `pcbparts` and local datasheets.

If two skills disagree, the manufacturer datasheet, the selected fabricator's current rules, and the user's requirement win. Record the conflict in `docs/design-decisions/`.

## Write lock

Only one agent may edit a given `.kicad_sch` or `.kicad_pcb` at a time. Close the KiCad editor before MCP or script writes. After a disk edit, reopen the project in the MCP before the next MCP save.
