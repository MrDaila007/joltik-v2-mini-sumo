# CAD agent environment

The assembly lives in `CAD/`. Existing `SolidWorks/`, `STEP/`, `STL/`, and `CUT/` were left unchanged.
Redeploy on another machine: `docs/agent-deploy.md`.

## Already found on this machine

- Ubuntu 24.04, `git`, `python3` 3.12, `node`, `npx`
- SolidCraft 0.67.1: `/usr/bin/solidcraft` and `/usr/bin/solidcraft-cli`
- SolidCraft MCP is already registered globally in Claude Code, Cursor, and Codex as `solidcraft-cli mcp`

## Install manually

Heavy packages were not installed without confirmation.

1. **FreeCAD** — `freecad` / `freecadcmd` are not on this system. Install 1.0 or newer.
2. **uv / uvx** — needed for `uvx freecad-mcp`.
3. **trimesh** — optional, for `scripts/check_mesh.py`.
4. **cargo** — not needed: SolidCraft is already installed from a package.

After installing FreeCAD, run:

```bash
CAD/scripts/install_freecad_addon.sh
```

The script copies `CAD/vendor/FreeCADMCP` into the user `Mod` folder.

## Skills

Canonical location: `CAD/.agents/skills/`. The same directories are visible through links:

- `CAD/.claude/skills`
- `CAD/.cursor/skills`
- `CAD/.codex/skills`

| Skill | Source |
| --- | --- |
| `solidcraft-modeling`, `solidcraft-sheetmetal`, `solidcraft-editing`, `solidcraft-mechanisms`, `solidcraft-checking`, `solidcraft-reporting`, `solidcraft-plugins` | `tangency-labs/solidcraft` |
| `freecad-user`, `freecad-power-user`, `freecad-developer` | `glotoff/freecad-skills` |
| `cad-design-review` | `RamunasSab/cad-design-review` |
| `mechanical-ai-skill` | `almightyshui/Mechanical-AI-Skill` |

FreeCAD documentation index: `CAD/data/freecad_doc_index.json`. Search:

```bash
python3 CAD/scripts/freecad_doc_query.py Pad
```

## MCP

| Server | State | Start |
| --- | --- | --- |
| `solidcraft` | enabled | `solidcraft-cli mcp --allow-path .` |
| `freecad` | enabled | `uvx freecad-mcp` |
| `freecad-cam` | disabled | `python3 vendor/blwfish-freecad-mcp/freecad_mcp_server.py` |

Configs:

- `CAD/.mcp.json` — Claude Code and the shared format
- `CAD/.cursor/mcp.json` — Cursor
- `CAD/.codex/config.toml` — Codex
- `CAD/.grok/config.toml` — Grok

Open the CAD session from `CAD/`, otherwise the client may pick up the root PCB servers.

### How to start SolidCraft

The current version uses stdio, not a separate HTTP server on 7878.

Normal mode, already used by the config:

```bash
solidcraft-cli mcp --allow-path .
```

The agent client starts this command itself. If SolidCraft is open and **Preferences → Assistant → Agents through MCP → Let AI agents connect** is enabled, the server attaches to the window. Otherwise it starts a headless session.

Live window on port 7878, as requested in the original task:

```bash
solidcraft --control 7878
solidcraft-cli mcp --connect 127.0.0.1:7878 --allow-path .
```

Without `--control`, the current app listens for agents on `127.0.0.1:27878`.

### How to start FreeCAD

1. Install FreeCAD and `uv`.
2. Run `CAD/scripts/install_freecad_addon.sh`.
3. Open FreeCAD.
4. Select the **MCP Addon** workbench.
5. Click **Start RPC Server**. By default RPC listens on `127.0.0.1:9875`.
6. Restart the agent session so `uvx freecad-mcp` is picked up.

The `blwfish/freecad-mcp` profile stays disabled. Its AICopilot must not be installed next to FreeCADMCP while the primary `freecad` server is enabled. To start CAM, first install dependencies from `CAD/vendor/blwfish-freecad-mcp/requirements.txt`, copy `AICopilot` into `Mod`, and only then enable `freecad-cam`.

## Manual checklist

- [ ] Open the agent from the `CAD/` directory
- [ ] Confirm `solidcraft` is in the MCP list
- [ ] For a live window, run `solidcraft --control 7878` or enable agent access in SolidCraft settings
- [ ] Install FreeCAD and `uv`
- [ ] Run `scripts/install_freecad_addon.sh`
- [ ] In FreeCAD: **MCP Addon** → **Start RPC Server**
- [ ] Restart the agent session and confirm the `freecad` server appears
- [ ] Do not enable `freecad-cam` while the primary FreeCAD MCP is running

Environment check:

```bash
CAD/scripts/check_cad_env.sh
```

## Smoke Test

Prompt for checking the stack:

```text
Build a parametric L-bracket in SolidCraft.
Flange size 60×40×40 mm, thickness 4 mm, two stiffening ribs,
two M6 mounting holes with 6.6 mm clearance.
First record the origin, 3D-print process, and expected bounding box.
After modeling, check body validity, bounding box, and volume,
take isometric and front screenshots, save the .sc in cad/solidcraft/,
export STEP to exports/step/, and put the screenshot plus a short report in reports/.
```

Expected minimum: one body, through holes, ribs in the inner corner, STEP opens, and the report contains measured numbers, not only pictures.
