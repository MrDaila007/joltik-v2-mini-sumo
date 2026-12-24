# Benchmark method (CAD and PCB agent stacks)

Recorded 2026-12-23. Shared method for `../cad/benchmarks/TASKS.md` and `../pcb/benchmarks/TASKS.md`.

## What we compare

A **stack** is one combination of model + client + MCP servers + skills + roles. Name it in the
results file, for example `claude-opus+codex-cli`, `claude-opus+kicad-mcp+pcb-skills`,
`claude-opus+solidcraft-mcp`, `claude-opus+freecad-mcp`.

A **variant** is the one thing changed between runs of the same stack:

| Variant | Meaning |
| --- | --- |
| `baseline` | Stack as committed in this repo (skills, roles, AGENTS.md rules on). |
| `no-skills` | Same MCP servers, skills folder hidden from the client. |
| `no-mcp` | Skills on, MCP off; agent may only use CLI scripts (`kicad-cli`, `solidcraft-cli`, `FreeCADCmd`). |
| `alt-mcp` | Different MCP for the same job (FreeCAD vs SolidCraft; another KiCad MCP). |
| `alt-model` | Same stack, other model. |

Change one thing per variant. Otherwise the result cannot be attributed.

## Run rules

1. Each run starts in a clean scratch copy: `git worktree add ../bench-<task>-<run> <commit>`.
   Never run a benchmark in the main checkout and never write to `PCB/boards/` or `CAD/SolidWorks/`.
2. Give the agent the task prompt verbatim from `TASKS.md`. No extra hints during the run.
   Any message you send during the run counts as one `human_interventions`.
3. Stop the run at the task time limit (default 60 min) or when the agent says it is done.
4. Score with the task's automatable acceptance checks only, never with the agent's own claim.
5. At least 3 runs per (task, stack, variant); agents are not deterministic.
6. After scoring, move the worktree to Trash (`gio trash`) and `git worktree prune`.

## Metrics

| Column | How to get it |
| --- | --- |
| `passed` | 1 when every acceptance check passed, else 0. |
| `checks_passed` / `checks_total` | Partial credit. |
| `wall_min` | Wall-clock minutes from prompt to final answer. |
| `tool_calls` | Count from the session transcript. |
| `tokens_total`, `cost_usd` | From the client usage report (`/cost` in Claude Code, Codex usage log). Leave empty if unknown. |
| `human_interventions` | Messages you had to send mid-run. |
| `notes` | Failure mode in a few words: wrong direction, hallucinated number, MCP hang, etc. |

Template: `results-template.csv`. One CSV per stack is fine: `../cad/benchmarks/results/<stack>.csv`.

## Report

```bash
python3 agent-kit/bench/summarize.py agent-kit/cad/benchmarks/results/*.csv
python3 agent-kit/bench/summarize.py agent-kit/pcb/benchmarks/results/*.csv
python3 agent-kit/bench/summarize.py --self-test
```

Paste the table into `journal/` with the date, the commit of `agent-kit/`, and the tool versions
(SolidCraft, FreeCAD, KiCad, KiCAD-MCP-Server, skill SHAs).
