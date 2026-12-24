#!/usr/bin/env python3
"""Aggregate benchmark run logs into a Markdown table.

Usage: python3 agent-kit/bench/summarize.py agent-kit/cad/benchmarks/results/*.csv [...]
       python3 agent-kit/bench/summarize.py --self-test

Input CSV columns: see agent-kit/bench/results-template.csv.
Groups by (task_id, stack, variant); prints pass rate, check score and medians.
"""
import csv
import statistics
import sys
from collections import defaultdict

REQUIRED = ["task_id", "stack", "variant", "passed", "checks_passed", "checks_total",
            "wall_min", "tool_calls", "tokens_total", "cost_usd", "human_interventions"]
NUMERIC = REQUIRED[3:]


def load(paths):
    rows = []
    for path in paths:
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
            if missing:
                sys.exit(f"{path}: missing columns {missing}")
            for n, row in enumerate(reader, start=2):
                try:
                    rows.append({**row, **{c: float(row[c] or "nan") for c in NUMERIC}})
                except ValueError as e:
                    sys.exit(f"{path}:{n}: bad number ({e})")
    return rows


def med(values):
    vals = [v for v in values if v == v]  # drop NaN (not measured)
    return f"{statistics.median(vals):g}" if vals else "-"


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["task_id"], r["stack"], r["variant"])].append(r)
    out = ["| task | stack | variant | runs | pass rate | check score | wall min | tool calls | tokens | cost $ | human |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (task, stack, variant), rs in sorted(groups.items()):
        passed = sum(r["passed"] for r in rs)
        score = sum(r["checks_passed"] for r in rs) / max(sum(r["checks_total"] for r in rs), 1)
        out.append(f"| {task} | {stack} | {variant} | {len(rs)} | {passed:g}/{len(rs)} | {score:.0%} | "
                   + " | ".join(med(r[c] for r in rs) for c in
                                ["wall_min", "tool_calls", "tokens_total", "cost_usd", "human_interventions"])
                   + " |")
    return "\n".join(out)


def self_test():
    rows = [dict(task_id="T1", stack="s", variant="v", passed=p, checks_passed=c, checks_total=4,
                 wall_min=w, tool_calls=10, tokens_total=float("nan"), cost_usd=1, human_interventions=0)
            for p, c, w in [(1, 4, 10), (0, 2, 20), (1, 4, 30)]]
    table = summarize(rows)
    assert "| T1 | s | v | 3 | 2/3 | 83% | 20 | 10 | - | 1 | 0 |" in table, table
    print("self-test ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) < 2:
        sys.exit(__doc__)
    else:
        print(summarize(load(sys.argv[1:])))
