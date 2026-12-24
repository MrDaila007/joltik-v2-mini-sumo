# CAD agent kit

Recorded 2026-12-23. One place to see the CAD AI-agent stack of Joltik V2: MCP servers, skills,
check scripts, findings and benchmarks. Entries here are **links** to the working copies, so the
live setup in `CAD/` keeps working and nothing is duplicated.

Operating rules: [`CAD/AGENTS.md`](../../CAD/AGENTS.md). Install and redeploy:
[`CAD/docs/agent-deploy.md`](../../CAD/docs/agent-deploy.md), [`CAD/SETUP_CAD_AGENT.md`](../../CAD/SETUP_CAD_AGENT.md).

## Layout

| Path | Points to | What |
| --- | --- | --- |
| `skills/` | `CAD/.agents/skills/` | All CAD skills (canonical copy, in git). |
| `mcp/` | `CAD/.mcp.json`, `CAD/.cursor/mcp.json`, `CAD/.codex/config.toml`, `CAD/.grok/config.toml` | MCP config per client. |
| `mcp-servers/` | `CAD/vendor/` | Vendored MCP servers: `FreeCADMCP` addon, disabled `blwfish-freecad-mcp` CAM profile. |
| `scripts/` | `CAD/scripts/` | Env check, mesh check, SolidCraft design check, FreeCAD doc search, redeploy. |
| `FINDINGS.md` | — | What worked, what did not, workarounds, open gaps. |
| `benchmarks/TASKS.md` | — | Reproducible benchmark tasks from real Joltik work. |
| `benchmarks/results/` | — | Run logs (CSV), see [`../bench/README.md`](../bench/README.md). |

## MCP servers

| Server | State | Command | Upstream |
| --- | --- | --- | --- |
| `solidcraft` | enabled | `solidcraft-cli mcp --allow-path .` (open session from `CAD/`) | https://solidcraft.io |
| `freecad` | enabled | `uvx freecad-mcp` + FreeCAD **MCP Addon → Start RPC Server** (`127.0.0.1:9875`) | https://github.com/neka-nat/freecad-mcp |
| `freecad-cam` | disabled | `python3 vendor/blwfish-freecad-mcp/freecad_mcp_server.py` | blwfish/freecad-mcp |

Do not enable `freecad` and `freecad-cam` together.

## Skills

All CAD skills are third-party, copied at a pinned SHA (see `CAD/docs/agent-deploy.md`).
The project-specific layer is `joltik-cad-agent` (our rules + findings).

| Skill | Source | Role |
| --- | --- | --- |
| `joltik-cad-agent` | this repo | Project workflow and lessons; load first. |
| `solidcraft-modeling`, `-editing`, `-checking`, `-sheetmetal`, `-mechanisms`, `-plugins`, `-reporting` | tangency-labs/solidcraft `082553b` | SolidCraft MCP usage. |
| `freecad-user`, `freecad-power-user`, `freecad-developer` | glotoff/freecad-skills `9fe36d3` | FreeCAD usage and scripting. |
| `cad-design-review` | RamunasSab/cad-design-review `78f650d` | Fits, tolerances, GD&T, DFM. |
| `mechanical-ai-skill` | almightyshui/Mechanical-AI-Skill `f15480d` | STEP BOM, interference, basic FEA (freemium; returns `enterprise_required` for paid parts). |

## Project build scripts (our code under test)

`CAD/cad/solidcraft/*/` hold the SolidCraft build scripts for each part (`main_chassis`, `top_cover_v22`,
`chassis_v22`, `assembly_v22`, `_plan_v22/sensor_coverage`, …). They are the reference outputs for the benchmarks.
