# Joltik agent kit

Recorded 2026-12-23. The AI-agent tooling of this repo, gathered in one folder and split by domain
so each stack can be analysed and benchmarked on its own.

| Folder | Contents |
| --- | --- |
| [`cad/`](cad/README.md) | SolidCraft + FreeCAD MCP, CAD skills, check scripts, findings, CAD benchmark tasks. |
| [`pcb/`](pcb/README.md) | KiCad + pcbparts MCP, PCB skills, 10 engineering roles, scripts, findings, PCB benchmark tasks. |
| [`bench/`](bench/README.md) | Shared benchmark method, results CSV template, `summarize.py`. |

## How the folder is built

- Skills, MCP configs, roles and scripts are **symlinks** to their working locations
  (`CAD/.agents/skills`, `PCB/.agents/skills`, `.grok/agents`, …). Clients keep loading them from there;
  editing through `agent-kit/` edits the real file.
- Third-party skills are pinned by SHA: CAD in `CAD/docs/agent-deploy.md`, PCB in `PCB/scripts/install_skills.sh`.
- Our own layer is two project skills, `joltik-cad-agent` and `joltik-pcb-agent`, plus `FINDINGS.md`
  in each domain. They hold what we learned while building Joltik Rev 2.1/2.2.

## Benchmark in three steps

1. Pick tasks from `cad/benchmarks/TASKS.md` or `pcb/benchmarks/TASKS.md`.
2. Run each (task, stack, variant) at least 3 times in a scratch worktree, per `bench/README.md`.
3. Log rows to `<domain>/benchmarks/results/<stack>.csv` and run `python3 agent-kit/bench/summarize.py`.
