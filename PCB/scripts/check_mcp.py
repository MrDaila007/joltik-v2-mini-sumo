#!/usr/bin/env python3
"""Handshake KiCad MCP and pcbparts MCP and print tool counts."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcp_client import HttpMcp, StdioMcp

PCB = Path(__file__).resolve().parents[1]
KICAD_SERVER = os.environ.get("KICAD_MCP_SERVER", os.path.expanduser("~/KiCAD-MCP-Server/dist/index.js"))
KICAD_PYTHON = os.environ.get("KICAD_PYTHON", os.path.expanduser("~/KiCAD-MCP-Server/.venv/bin/python"))
PCBPARTS_URL = os.environ.get("PCBPARTS_MCP_URL", "https://pcbparts.dev/mcp")

REQUIRED_KICAD = [
    "create_project",
    "add_schematic_component",
    "search_symbols",
    "search_footprints",
    "place_component",
    "route_pad_to_pad",
    "run_erc",
    "run_drc",
    "export_gerber",
    "export_bom",
]
REQUIRED_PARTS = [
    "jlc_search",
    "jlc_get_part",
    "jlc_stock_check",
    "jlc_find_alternatives",
    "jlc_get_pinout",
]


def names(tools: list[dict]) -> set[str]:
    return {tool.get("name", "") for tool in tools}


def main() -> int:
    report: dict = {"kicad": {}, "pcbparts": {}}
    status = 0

    client = StdioMcp(
        ["node", KICAD_SERVER],
        env={"KICAD_PYTHON": KICAD_PYTHON},
        timeout=90,
    )
    try:
        init = client.initialize()
        tools = client.list_tools()
        have = names(tools)
        missing = [name for name in REQUIRED_KICAD if name not in have]
        report["kicad"] = {
            "ok": not missing,
            "server": init.get("serverInfo", {}),
            "tool_count": len(tools),
            "missing_required": missing,
        }
        if missing:
            status = 1
    except Exception as exc:  # noqa: BLE001
        report["kicad"] = {"ok": False, "error": str(exc)}
        status = 1
    finally:
        client.close()

    try:
        http = HttpMcp(PCBPARTS_URL)
        init = http.initialize()
        tools = http.list_tools()
        have = names(tools)
        missing = [name for name in REQUIRED_PARTS if name not in have]
        search = http.call("jlc_search", {"query": "LED red 0603", "limit": 3})
        report["pcbparts"] = {
            "ok": not missing,
            "server": init.get("serverInfo", {}),
            "tool_count": len(tools),
            "missing_required": missing,
            "sample_search": search,
        }
        if missing:
            status = 1
    except Exception as exc:  # noqa: BLE001
        report["pcbparts"] = {"ok": False, "error": str(exc)}
        status = 1

    out = PCB / "reports" / "review" / "mcp-check.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "sample_search"} for k, v in report.items()}, indent=2))
    print(f"wrote {out}")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
