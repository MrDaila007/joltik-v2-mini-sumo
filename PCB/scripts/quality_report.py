#!/usr/bin/env python3
"""Collect ERC/DRC JSON reports into a project quality summary."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def load(path: Path) -> dict:
    if not path.exists():
        return {"missing": True, "path": str(path)}
    return json.loads(path.read_text(encoding="utf-8"))


def count_violations(report: dict) -> dict:
    if report.get("missing"):
        return report
    violations = report.get("violations")
    if violations is None and isinstance(report.get("sheets"), list):
        violations = []
        for sheet in report["sheets"]:
            violations.extend(sheet.get("violations") or [])
    if violations is None:
        violations = []
    if isinstance(violations, dict):
        items = []
        for value in violations.values():
            if isinstance(value, list):
                items.extend(value)
        violations = items
    if not isinstance(violations, list):
        violations = []
    by_sev: dict[str, int] = {}
    for item in violations:
        sev = str(item.get("severity", "unknown"))
        by_sev[sev] = by_sev.get(sev, 0) + 1
    return {
        "path": report.get("source") or report.get("coordinate_units"),
        "violation_count": len(violations),
        "by_severity": by_sev,
        "unconnected": len(report.get("unconnected_items") or []),
    }


def main() -> int:
    if len(sys.argv) < 4:
        print("usage: quality_report.py <erc.json> <drc.json> <out.md>", file=sys.stderr)
        return 2
    erc = count_violations(load(Path(sys.argv[1])))
    drc = count_violations(load(Path(sys.argv[2])))
    out = Path(sys.argv[3])
    lines = [
        "# Project quality report",
        "",
        "This report records tool output. A clean DRC is not proof that the circuit works.",
        "",
        "## ERC",
        "",
        "```json",
        json.dumps(erc, indent=2),
        "```",
        "",
        "## DRC",
        "",
        "```json",
        json.dumps(drc, indent=2),
        "```",
        "",
    ]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
