# CLAUDE.md

CAD agent rules for this directory are in `AGENTS.md`. Read it before modeling, checking, and export.

Repository-wide language and journal rules are in the root `AGENTS.md`. Write session notes to `journal/`.

In short:

- New parametric parts, sheet metal, and hinges — SolidCraft.
- Complex B-Rep, foreign STEP, FEM, and CAM — FreeCAD.
- Exchange between them — through `exports/step/`.
- Before modeling, record size, origin, process, and critical mates.
- After a major stage, check the body, bounding box, volume/mass, and a screenshot.
- Put finished files in `exports/` and reports in `reports/`.

MCP startup and the manual checklist: `SETUP_CAD_AGENT.md`.
Redeploy on another machine: `docs/agent-deploy.md`.
