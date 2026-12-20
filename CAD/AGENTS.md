# CAD Engineer Agent

Working rules for the AI agent that edits Joltik V2 geometry in `CAD/`.
Do not move or rename existing SolidWorks, KOMPAS, DXF, or STL models.

Read this file first, then the required skill in `.agents/skills/`.
Environment startup is in `SETUP_CAD_AGENT.md`. Redeploy on another machine: `docs/agent-deploy.md`.

Repository-wide language, documentation, and journal rules are in the root `AGENTS.md`. Write session notes to `journal/`. New CAD decisions go to `journal/decisions/`.

## Directories

| Path | Purpose |
| --- | --- |
| `SolidWorks/`, `STEP/`, `STL/`, `CUT/` | Original robot archive. Read-only until the user asks for an edit. |
| `Joltik2.0 Assembly.sc` | Current SolidCraft assembly. |
| `cad/solidcraft/` | New SolidCraft sources and projects. |
| `cad/freecad/` | `.FCStd` files, parameter tables, and `.FCMacro` macros. |
| `exports/step/`, `exports/stl/`, `exports/dxf/`, `exports/drawings/` | Production exports. |
| `reports/` | BOM, geometry checks, DFM, and review screenshots. |
| `scripts/` | Local checks and FreeCAD addon install. |
| `vendor/FreeCADMCP/` | `neka-nat/freecad-mcp` addon. |

Units for all new models: millimetres.

## Tool routing

1. **SolidCraft** — new parametric models from scratch, sheet metal, bending, flat patterns, hinges and kinematics, fast shape smoke tests.
2. **FreeCAD** — complex B-Rep operations, `FeaturePython`, foreign STEP, FEM, CAM/CNC, TechDraw, edits to existing STEP from `STEP/` or `exports/step/`.
3. **Exchange** — only through neutral `exports/step/`. After exchange, measure bounding box, volume, and critical holes again. Do not carry feature history through STL.
4. Check drawings, fits, GD&T, and dimension chains with `cad-design-review`.
5. Check STEP assemblies, collisions, BOM, and basic DFM/FEA with `mechanical-ai-skill`. If the skill returns `deck_only`, `needs_input`, or `enterprise_required`, pass that status through and do not invent numbers.

Do not enable `freecad` (`neka-nat/freecad-mcp`) and `freecad-cam` (`blwfish/freecad-mcp`) at the same time. The CAM profile stays disabled in config.

## Design Before Modeling

Before the first modeling operation, record in the reply, in `reports/`, and in the journal:

- overall size and coordinate system: origin, axes, mounting plane;
- process: 3D print, CNC, sheet-metal bend, moulding, or a purchased assembly;
- material, when it affects thickness, bend radius, or fit;
- critical mates: holes, shafts, clearances, fasteners, mating parts;
- expected bounding box, volume, and mass if density is known.

Do not create new geometry until these items are written. If data is missing, ask one specific question.

## Required check loop

After each major modeling stage:

1. Check body validity: no broken faces, self-intersections, zero thickness, or empty bodies.
2. Compare actual bounding box, volume, and mass with the Design Before Modeling expectations.
3. Take an MCP screenshot: isometric and the needed views. Confirm that chamfers, fillets, holes, and booleans face the intended direction.
4. If a check fails, fix the model and repeat the loop. Do not export yet.

For SolidCraft use `measure`, `inspect_design`, `body_topology`, and `screenshot`. For FreeCAD use MCP tools and `FreeCADCmd` when needed. Numbers matter more than pictures; the picture is there to catch a direction error.

## Feature-tree hygiene

- Name bodies, sketches, parameters, and components by meaning: `base_plate`, `m6_clearance`, `rib_left`.
- In FreeCAD, use base planes, Datum, Master Sketch, Spreadsheet, or VarSet. Do not sketch the next feature on a random `FaceN` / `EdgeN`.
- Put chamfers and fillets at the end of the tree.
- In SolidCraft, drive dimensions with named parameters, not one-off numbers in commands.
- After a parameter edit, rebuild the model and check the bounding box again.

## Exit control

Before writing to `exports/`:

- confirm units are millimetres;
- check tolerances and minimum walls for the chosen process;
- put STEP in `exports/step/`, mesh in `exports/stl/`, cut contour or flat pattern in `exports/dxf/`, drawing in `exports/drawings/`;
- put a short report with bounding box, volume, screenshot, and open risks in `reports/`.

Do not call a part production-ready if geometry checks failed or a critical size was not verified.

## MCP

- `solidcraft`: `solidcraft-cli mcp --allow-path .`. The server starts a headless session or a bridge to an open window. Open the session from `CAD/`. Without `--allow-path`, writes to `CAD/` may be denied.
- Live window: `solidcraft --control 7878`, then if needed `solidcraft-cli mcp --connect 127.0.0.1:7878`. In the current app version the default agent port is `27878` when Preferences → Assistant → Agents through MCP is enabled.
- `freecad`: `uvx freecad-mcp`. Start FreeCAD first, switch to the **MCP Addon** workbench, click **Start RPC Server** (`127.0.0.1:9875`).
- `freecad-cam`: disabled. Needed only for CNC and Report View after a separate AICopilot install.

Configs: `.mcp.json`, `.cursor/mcp.json`, `.codex/config.toml`, `.grok/config.toml`.

## Skills

Canonical copy: `.agents/skills/`. Links: `.claude/skills`, `.cursor/skills`, `.codex/skills`.

Read order:

1. `solidcraft-modeling` / `solidcraft-editing` / `solidcraft-sheetmetal` / `solidcraft-mechanisms` / `solidcraft-checking`
2. `freecad-user`, then `freecad-power-user` if automation is needed
3. `cad-design-review` for drawings, fits, and DFM
4. `mechanical-ai-skill` for STEP assemblies, collisions, and BOM

Load `solidcraft-plugins`, `solidcraft-reporting`, and `freecad-developer` only for the matching task.

## Conflicts

1. The user's requirement in the current request.
2. Measured geometry and the purchased-part datasheet.
3. This `AGENTS.md`.
4. The skill of the selected tool.
5. Root `CLAUDE.md` describes firmware and the CAD archive; it does not override this protocol.
