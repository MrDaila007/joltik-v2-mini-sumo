# PCB agent kit

Recorded 2026-12-23. One place to see the PCB AI-agent stack of Joltik V2: MCP servers, skills,
engineering roles, scripts, findings and benchmarks. Entries here are **links** to the working
copies, so the live setup in `PCB/` keeps working and nothing is duplicated.

Operating rules: [`PCB/AGENTS.md`](../../PCB/AGENTS.md). Install: [`PCB/docs/tools-deploy.md`](../../PCB/docs/tools-deploy.md),
[`PCB/docs/environment.md`](../../PCB/docs/environment.md). Env: `source PCB/scripts/pcb-env.sh`.

## Layout

| Path | Points to | What |
| --- | --- | --- |
| `skills/` | `PCB/.agents/skills/` | Skill links; third-party originals live in `PCB/vendor/` (git-ignored, installed by `PCB/scripts/install_skills.sh` at pinned SHAs). |
| `roles/`, `roles-codex/` | `.grok/agents/`, `.codex/agents/` | 10 engineering roles (lead, circuit, component, SPICE, layout, power, SI/EMC, verification, manufacturing, bring-up). Claude Code sees them via `.claude/agents`. |
| `mcp/` | root and `PCB/` Codex/Grok configs, `kicad-mcp.sh`, `mcp_client.py` | MCP config per client, the KiCad MCP launcher, and the Python stdio MCP client used from scripts. |
| `scripts/` | `PCB/scripts/` | ERC/DRC/BOM/fab/pos export, panelize, quality report, schematic generators, smoke test. |
| `FINDINGS.md` | — | What worked, what did not, workarounds, open gaps. |
| `benchmarks/TASKS.md` | — | Reproducible benchmark tasks from real Joltik work. |
| `benchmarks/results/` | — | Run logs (CSV), see [`../bench/README.md`](../bench/README.md). |

## MCP servers

| Server | Command | Notes |
| --- | --- | --- |
| `kicad` | `bash PCB/scripts/kicad-mcp.sh` → mixelpixx/KiCAD-MCP-Server 2.10.0 | Paths from `PCB/scripts/local.env`. Only one KiCad-writing MCP at a time. |
| `pcbparts` | `https://pcbparts.dev/mcp` | Part search, stock, datasheets, EasyEDA footprints. |

There is no Claude Code `.mcp.json` for PCB; Claude sessions drive KiCad MCP through `PCB/scripts/mcp_client.py`
or `kicad-cli` scripts. Codex and Grok load the servers from their configs.

## Skills

| Skill | Source (pinned in `install_skills.sh`) | Role |
| --- | --- | --- |
| `joltik-pcb-agent` | this repo | Project workflow and lessons; load first. |
| `pcb-codex-adapter` | this repo | Maps vendored skills written for Claude Code onto Codex/Grok; skill and MCP routing. |
| `pcb-design-workflow`, `kicad-mcp`, `pcb-schematic`, `pcb-placement`, `pcb-routing`, `pcb-verify`, `pcb-current-check`, `pcb-fab-export` | hminhphi/kicad-pcb-workflow `7d457cc` | KiCad execution. |
| `pcb-layout-design` | studio-edul/pcb-layout-skill `6292162` | Placement checks, copper calculators. |
| `power-pcb-design` | ChengminLi/AI-PCB-layout `e1b9a64` | Power stages, human gates. |
| `kicad`, `spice`, `emc`, `datasheets`, `bom`, `digikey`, `mouser`, `lcsc`, `element14`, `jlcpcb`, `pcbway` | aklofas/kicad-happy `6b9767e` | Review, simulation, sourcing, fab. Distributor skills need API keys. |
| `new-circuit`, `find-part`, `erc-rules`, `design-review` | nickkraakman/skidl-skills `1b33fb9` | SKiDL schematic flow. |

## External tools

KiCad 10 (Flatpak, `kicad-cli` via `PCB/tools/bin` wrapper), Freerouting (`PCB/tools/freerouting`, `export_dsn.py`),
ngspice (`PCB/tools/ngspice`), JRE 21. Not in git; see `PCB/docs/tools-deploy.md`.
