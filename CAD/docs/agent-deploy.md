# CAD agent setup and redeploy

Recorded 2026-12-20. Use this note to bring up the same FreeCAD + SolidCraft environment on another machine.
This document does not describe the robot models.

After install, from `CAD/`:

```bash
scripts/redeploy_cad_agent.sh
scripts/check_cad_env.sh
```

Open the agent session from `CAD/`. Otherwise the client may pick up the root PCB MCP servers.

## What must already be on the machine

These programs are not part of the repository.

| Item | Why | On the 2026-12-20 build machine |
| --- | --- | --- |
| git | clone the repository | 2.43.0 |
| Python 3.12+ | check scripts and the CAM profile | 3.12.3 |
| SolidCraft | parametric, sheet metal, MCP | 0.67.1, `solidcraft` and `solidcraft-cli` on `PATH` |
| FreeCAD 1.0+ | B-Rep, STEP, FEM, CAM | was not installed |
| uv / uvx | run `freecad-mcp` | was not installed |
| Node.js | not required for CAD MCP | 24.24.0 was present |

`cargo` is not needed for this install: SolidCraft is installed from a ready package.
`trimesh` is needed only for `scripts/check_mesh.py`.

SolidCraft: https://solidcraft.io/download  
FreeCAD: https://www.freecad.org/downloads.php  
uv: https://docs.astral.sh/uv/guides/tools/

On Windows, `solidcraft-cli` and `python3` must be on `PATH`. If the binary has another name, edit the four MCP configs.

## What is in git

- rules `CAD/AGENTS.md` and `CAD/CLAUDE.md`
- local checklist `CAD/SETUP_CAD_AGENT.md`
- this note
- skills `CAD/.agents/skills/`
- links `CAD/.claude/skills`, `CAD/.cursor/skills`, `CAD/.codex/skills`
- MCP configs:
  - `CAD/.mcp.json`
  - `CAD/.cursor/mcp.json`
  - `CAD/.codex/config.toml`
  - `CAD/.grok/config.toml`
- scripts `CAD/scripts/`
- FreeCAD documentation index `CAD/data/freecad_doc_index.json`
- addon `CAD/vendor/FreeCADMCP/`
- disabled CAM profile `CAD/vendor/blwfish-freecad-mcp/`
- empty working directories `cad/`, `exports/`, `reports/`

Configs have no absolute paths from this machine. `solidcraft-cli` is taken from `PATH`. `--allow-path .` allows writes in the current session directory, so the session must be opened from `CAD/`.

## Skills

Skills are already copied into `CAD/.agents/skills/`. On a new machine they do not need to be cloned again if the repository came from git.

Sources at build time:

| Repository | SHA | Taken |
| --- | --- | --- |
| https://github.com/tangency-labs/solidcraft | `082553b7556632401fd17b48cb8f18ef4f54cace` | `solidcraft-modeling`, `solidcraft-sheetmetal`, `solidcraft-editing`, `solidcraft-mechanisms`, `solidcraft-checking`, `solidcraft-reporting`, `solidcraft-plugins` |
| https://github.com/glotoff/freecad-skills | `9fe36d37dfb1a0684b277a9d143876d45d1f6b15` | `freecad-user`, `freecad-power-user`, `freecad-developer` |
| https://github.com/RamunasSab/cad-design-review | `78f650ddf84f05672dbba5e05e1c42e05365f7bd` | `cad-design-review` |
| https://github.com/almightyshui/Mechanical-AI-Skill | `f15480dc5a50f3c583cb43965dc99ad944ee6f2c` | `mechanical-ai-skill` |

To update a skill, clone the repository and copy the skill folder into `CAD/.agents/skills/` again. The `.claude/skills`, `.cursor/skills`, and `.codex/skills` links pick up the update.

## MCP

| Server | State | Command |
| --- | --- | --- |
| `solidcraft` | enabled | `solidcraft-cli mcp --allow-path .` |
| `freecad` | enabled | `uvx freecad-mcp` |
| `freecad-cam` | disabled | `python3 vendor/blwfish-freecad-mcp/freecad_mcp_server.py` |

Primary FreeCAD MCP: https://github.com/neka-nat/freecad-mcp  
SHA at build time: `987dfb4b929535db18e69bd5b714b905e94e9af4`  
The addon lives in `CAD/vendor/FreeCADMCP/`. The server is installed through `uvx`; its Python package is not stored in git.

CAM / Report View MCP: https://github.com/blwfish/freecad-mcp  
SHA at build time: `756214fbabdb4a733ba4868f96b2c9dd9f90566c`  
The profile is disabled so it does not conflict with `freecad`. Do not enable both FreeCAD MCP servers at once.

SolidCraft MCP in this version uses stdio, not a separate HTTP server on 7878.

Normal start, already done by the config:

```bash
solidcraft-cli mcp --allow-path .
```

Live window on port 7878:

```bash
solidcraft --control 7878
solidcraft-cli mcp --connect 127.0.0.1:7878 --allow-path .
```

Without `--control`, the current app listens for agents on `127.0.0.1:27878` if **Preferences → Assistant → Agents through MCP → Let AI agents connect** is enabled.

FreeCAD RPC after the addon starts: `127.0.0.1:9875`.

## Order on a new machine

1. Install git, Python 3.12+, and SolidCraft. Install FreeCAD and uv before working with FreeCAD MCP.
2. Clone this repository.
3. Confirm `solidcraft-cli` is on `PATH`. On Linux after the package install this is usually already true.
4. From `CAD/`, run `scripts/redeploy_cad_agent.sh`. The script restores skill links, copies `FreeCADMCP` into the user `Mod` folder, and prints status.
5. If FreeCAD is already installed: open it, select the **MCP Addon** workbench, click **Start RPC Server**.
6. Open a trusted agent project from `CAD/` and restart the session so MCP is picked up.
7. Check SolidCraft with the smoke test in `SETUP_CAD_AGENT.md`. Check FreeCAD only after FreeCAD and uv are installed.

On Linux the FreeCAD addon usually lands in `~/.FreeCAD/Mod/FreeCADMCP` or `~/.local/share/FreeCAD/Mod/FreeCADMCP`. The script asks FreeCAD for the path if the binary is on `PATH`.

## Intentionally left out of the install

- `CAD/Joltik2.0 Assembly.sc`: local SolidCraft assembly, not part of the agent environment
- `CAD/.tmp_setup/`: temporary clones
- `__pycache__/`, `*.FCBak`, `*.FCStd1`, intermediate FEM meshes
- FreeCAD addon installed in the home folder: the script installs it on each machine
- PCB environment: described in `PCB/docs/tools-deploy.md`
