#!/usr/bin/env python3
"""Create and check a separate low-voltage LED smoke-test board."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcp_client import HttpMcp, StdioMcp

PCB = Path(__file__).resolve().parents[1]
PROJ = PCB / "smoke-test" / "led-3v3"
NAME = "led_3v3"
SCH = PROJ / f"{NAME}.kicad_sch"
BOARD = PROJ / f"{NAME}.kicad_pcb"
LOG = PCB / "reports" / "review" / "smoke-test.json"


def unwrap(result):
    if isinstance(result, dict) and "content" in result:
        texts = [item.get("text", "") for item in result["content"] if item.get("type") == "text"]
        joined = "\n".join(texts)
        try:
            return json.loads(joined)
        except json.JSONDecodeError:
            return {"text": joined, "raw": result}
    return result


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=False, text=True, capture_output=True)


def main() -> int:
    evidence: dict = {"steps": []}
    if PROJ.exists():
        for child in PROJ.iterdir():
            if child.is_file():
                child.unlink()
    PROJ.mkdir(parents=True, exist_ok=True)

    parts = HttpMcp("https://pcbparts.dev/mcp")
    parts.initialize()
    led = unwrap(parts.call("jlc_search", {"query": "LED red 0603", "library_type": "basic", "limit": 1}))
    resistor = unwrap(parts.call("jlc_search", {"query": "330 ohm 0603", "limit": 1}))
    capacitor = unwrap(parts.call("jlc_search", {"query": "100nF 16V 0603", "limit": 1}))
    evidence["part_search"] = {"led": led, "resistor": resistor, "capacitor": capacitor}

    led_row = (led.get("results") or led.get("structuredContent", {}).get("results") or [{}])[0]
    if not led_row and isinstance(led, dict):
        # HttpMcp.call returns JSON-RPC result with content/structuredContent
        structured = led.get("structuredContent") if isinstance(led, dict) else None
        if structured:
            led_row = (structured.get("results") or [{}])[0]
    lcsc = led_row.get("lcsc")
    if lcsc:
        evidence["led_part"] = unwrap(parts.call("jlc_get_part", {"lcsc": lcsc}))
        evidence["led_pinout"] = unwrap(parts.call("jlc_get_pinout", {"lcsc": lcsc, "footprint": True}))
        evidence["led_alternatives"] = unwrap(parts.call("jlc_find_alternatives", {"lcsc": lcsc, "limit": 3}))

    client = StdioMcp(
        ["node", os.environ.get("KICAD_MCP_SERVER", os.path.expanduser("~/KiCAD-MCP-Server/dist/index.js"))],
        env={"KICAD_PYTHON": os.environ.get("KICAD_PYTHON", os.path.expanduser("~/KiCAD-MCP-Server/.venv/bin/python"))},
        timeout=120,
    )
    try:
        client.initialize()
        evidence["steps"].append({"create_project": unwrap(client.call("create_project", {"path": str(PROJ), "name": NAME}))})
        evidence["steps"].append({"open_project": unwrap(client.call("open_project", {"filename": str(PROJ / f"{NAME}.kicad_pro")}))})

        pins = {
            "Device:R": unwrap(client.call("list_symbol_pins", {"symbol": "Device:R"})),
            "Device:C": unwrap(client.call("list_symbol_pins", {"symbol": "Device:C"})),
            "Device:LED": unwrap(client.call("list_symbol_pins", {"symbol": "Device:LED"})),
            "Connector:Conn_01x02_Pin": unwrap(client.call("list_symbol_pins", {"symbol": "Connector:Conn_01x02_Pin"})),
        }
        evidence["symbol_pins"] = pins

        components = [
            {"symbol": "Connector:Conn_01x02_Pin", "reference": "J1", "value": "3V3_IN", "footprint": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "position": {"x": 50.8, "y": 50.8}},
            {"symbol": "Device:C", "reference": "C1", "value": "100nF", "footprint": "Capacitor_SMD:C_0603_1608Metric", "position": {"x": 76.2, "y": 50.8}},
            {"symbol": "Device:R", "reference": "R1", "value": "330", "footprint": "Resistor_SMD:R_0603_1608Metric", "position": {"x": 101.6, "y": 45.72}},
            {"symbol": "Device:LED", "reference": "D1", "value": "RED", "footprint": "LED_SMD:LED_0603_1608Metric", "position": {"x": 127.0, "y": 50.8}},
        ]
        for comp in components:
            evidence["steps"].append({
                "add_" + comp["reference"]: unwrap(client.call("add_schematic_component", {"schematicPath": str(SCH), **comp}))
            })

        connections = [
            ("J1", "1", "+3V3"),
            ("J1", "2", "GND"),
            ("C1", "1", "+3V3"),
            ("C1", "2", "GND"),
            ("R1", "1", "+3V3"),
            ("R1", "2", "LED_A"),
            ("D1", "A", "LED_A"),
            ("D1", "K", "GND"),
        ]
        for ref, pin, net in connections:
            evidence["steps"].append({
                f"connect_{ref}_{pin}": unwrap(client.call("connect_to_net", {
                    "schematicPath": str(SCH),
                    "componentRef": ref,
                    "pinName": pin,
                    "netName": net,
                }))
            })

        evidence["steps"].append({"erc_mcp": unwrap(client.call("run_erc", {"schematicPath": str(SCH)}))})
        evidence["steps"].append({"save_after_sch": unwrap(client.call("save_project", {}))})
        evidence["steps"].append({"create_board": unwrap(client.call("create_board_from_schematic", {
            "schematicPath": str(SCH),
            "boardPath": str(BOARD),
            "overwrite": True,
        }))})
        evidence["steps"].append({"outline": unwrap(client.call("add_board_outline", {
            "shape": "rectangle",
            "params": {"width": 30, "height": 20, "x": 0, "y": 0, "unit": "mm"},
        }))})
        evidence["steps"].append({"save_before_route": unwrap(client.call("save_project", {}))})

        evidence["steps"].append({"close": unwrap(client.call("close_project", {"save": True}))})
    finally:
        client.close()

    lib = run([sys.executable, str(PCB / "scripts" / "write_lib_tables.py"), str(PROJ)])
    route = run([str(PCB / "tools" / "bin" / "kicad-python"), str(PCB / "scripts" / "repair_smoke_route.py"), str(BOARD)])
    evidence["local_route"] = {
        "lib_tables": {"code": lib.returncode, "stdout": lib.stdout, "stderr": lib.stderr},
        "route": {"code": route.returncode, "stdout": route.stdout, "stderr": route.stderr},
    }

    erc = run([str(PCB / "scripts" / "run_erc.sh"), str(SCH), str(PCB / "reports" / "erc" / "led_3v3.erc.json")])
    drc = run([str(PCB / "scripts" / "run_drc.sh"), str(BOARD), str(PCB / "reports" / "drc" / "led_3v3.drc.json")])
    bom = run([str(PCB / "scripts" / "export_bom.sh"), str(SCH), str(PROJ / "fab" / "led_3v3.bom.csv")])
    fab = run([str(PCB / "scripts" / "export_fab.sh"), str(BOARD), str(PROJ / "fab")])
    pos = run([str(PCB / "scripts" / "export_pos.sh"), str(BOARD), str(PROJ / "fab" / "led_3v3.pos.csv")])
    load = run([
        str(PCB / "tools" / "bin" / "kicad-python"),
        "-c",
        "import pcbnew,sys; b=pcbnew.LoadBoard(sys.argv[1]); print(len(b.GetFootprints()), b.GetFileName())",
        str(BOARD),
    ])
    sch_pdf = run([
        str(PCB / "tools" / "bin" / "kicad-cli"),
        "sch", "export", "pdf",
        "--output", str(PROJ / "fab" / "led_3v3.sch.pdf"),
        str(SCH),
    ])

    evidence["cli"] = {
        "erc": {"code": erc.returncode, "stdout": erc.stdout, "stderr": erc.stderr},
        "drc": {"code": drc.returncode, "stdout": drc.stdout, "stderr": drc.stderr},
        "bom": {"code": bom.returncode, "stdout": bom.stdout, "stderr": bom.stderr},
        "fab": {"code": fab.returncode, "stdout": fab.stdout, "stderr": fab.stderr},
        "pos": {"code": pos.returncode, "stdout": pos.stdout, "stderr": pos.stderr},
        "load_board": {"code": load.returncode, "stdout": load.stdout, "stderr": load.stderr},
        "sch_pdf": {"code": sch_pdf.returncode, "stdout": sch_pdf.stdout, "stderr": sch_pdf.stderr},
        "files": {
            "project": (PROJ / f"{NAME}.kicad_pro").exists(),
            "schematic": SCH.exists(),
            "board": BOARD.exists(),
        },
    }

    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(evidence["cli"], indent=2, ensure_ascii=False))
    print(f"wrote {LOG}")
    failed = [name for name, item in evidence["cli"].items() if isinstance(item, dict) and item.get("code", 0) not in (0, None)]
    return 1 if failed or not all(evidence["cli"]["files"].values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
