---
name: joltik-cad-agent
description: Use first for any Joltik V2 CAD task in CAD/ (SolidCraft or FreeCAD) - rebuilding, editing or checking a part or the assembly, STEP exchange with the PCBs, mass/fit/interference checks. Gives the workflow that actually worked in this repo, known tool failures and their workarounds, and which vendored skill to load next.
---

# Joltik CAD agent

Project layer over the vendored SolidCraft/FreeCAD skills. Rules: `CAD/AGENTS.md`.
Evidence for every item: `agent-kit/cad/FINDINGS.md`.

## Workflow that worked (13/13 parts matched source)

1. Measure the reference first: `solidcraft-cli eval` on the source `.sc` with `model.faces`,
   `model.edges`, `inspect.holes`. Write bbox, volume, holes, dof expectations in the report
   **before** modeling (Design Before Modeling).
2. Build from text: a Python script emits a JSON command list, then
   `solidcraft-cli run part.json [--in base.sc] [--param k=v] --save part.sc --out part.step --out part.stl`.
   Commit the script and the JSON next to the `.sc`.
3. Test parameters with `run --param-check strict` / `--param k=v` into a scratch output; never overwrite the nominal `.sc`.
4. Accept by numbers: bbox, volume, hole table, dof, `inspect.compare` (point sampling, 0.05 mm) against the source STEP.
   Screenshots (`solidcraft-cli snapshot`) only catch direction errors.
5. Heavy booleans, imported-solid cuts, interference with boards/purchased parts, mass/CoM: FreeCAD headless,
   `freecad -c script.py < /dev/null` (stdin redirect so it exits).
6. Label every number Measured / Assumed / Calculated in the report.

## Known failures and workarounds

- `solidcraft-cli` may not be on PATH (flatpak install). Use
  `flatpak run --filesystem=<repo> --command=solidcraft-cli io.tangencylabs.solidcraft ...`.
  The MCP configs call bare `solidcraft-cli`, so the `solidcraft` MCP will not start until that is fixed.
- Check versions: 0.66.0 reads files up to format 93 and warns on newer files.
- SMLib boolean `split_intersecting_proto_edges` on main_chassis ↔ front_plate: mark the pair "unchecked", check in FreeCAD.
- Fillet "corner edge computation failure": retry with `tangent_chain: false`, report the volume delta.
- `inspect.holes` reports concave fillets and partial ears as holes: cross-check with faces or a picture.
- Face counts differ from source after rebuild; do not use them as acceptance.
- `fix` constraints give dof 0 but freeze geometry. dof 0 is not proof of a parametric model; test a parameter change.
- Saved assemblies store absolute link paths; `component.insert_design` grounds the first component, so insert order matters.
- `run --save` leaves `.sc.bak` next to outputs; do not commit them.
- Check scripts must not use absolute repo paths, solid indices, or inputs from git-ignored `PCB/.work/`.
  Regenerate board STEP with `kicad-cli pcb export step` inside the script or record the commit used.
- FreeCAD MCP needs FreeCAD ≥ 1.0 and the FreeCADMCP addon RPC server on 9875; verify with `CAD/scripts/check_cad_env.sh` before relying on it.

## Which vendored skill next

| Task | Skill |
| --- | --- |
| New part / edit / checks in SolidCraft | `solidcraft-modeling`, `solidcraft-editing`, `solidcraft-checking` |
| Bends, flat pattern | `solidcraft-sheetmetal` |
| Joints, motion | `solidcraft-mechanisms` |
| FreeCAD scripting | `freecad-power-user` (then `freecad-user`) |
| Fits, tolerances, DFM review | `cad-design-review` |
| STEP BOM, interference, basic FEA | `mechanical-ai-skill` (pass `enterprise_required`/`needs_input` through, never invent numbers) |
| SolidCraft bug to report upstream | `solidcraft-reporting` |
