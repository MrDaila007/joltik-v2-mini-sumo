#!/usr/bin/env python3
"""Panel both Rev 2.1 variants (TA6586 + DRV8874) into one board under 100x100 mm.

Run: tools/bin/kicad-python scripts/panelize.py   (needs pcb-env.sh sourced)
Output: panel/MiniSumo_panel.kicad_pcb. Regenerate after any board change; do not edit the panel by hand.
Rules from JLCPCB capabilities: 5 mm rails, 2 mm tooling holes, 1 mm fiducials, mouse bites, 2 mm gap.
"""
import os
import re
from pathlib import Path
from kikit.panelize import Panel, Origin
from kikit.units import mm
import pcbnew

ROOT = Path(os.environ.get("PCB_ROOT", Path(__file__).resolve().parents[1]))
OUT = ROOT / "panel" / "MiniSumo_panel.kicad_pcb"
BOARDS = ["TA6586", "DRV8874"]
GAP = 2 * mm


def renumber(ref):
    """R1 -> R101 so both variants have unique designators for the assembly BOM/CPL."""
    m = re.fullmatch(r"([A-Za-z]+)(\d+)", ref)
    return f"{m[1]}{int(m[2]) + 100}" if m else f"{ref}_2"


OUT.parent.mkdir(exist_ok=True)
panel = Panel(str(OUT))
first = ROOT / "boards/TA6586/MiniSumo_TA6586.kicad_pcb"
panel.inheritDesignSettings(str(first))
panel.inheritProperties(str(first))
y = 0
for v in BOARDS:
    area = panel.appendBoard(
        str(ROOT / f"boards/{v}/MiniSumo_{v}.kicad_pcb"), pcbnew.VECTOR2I(0, y),
        origin=Origin.TopLeft, tolerance=1 * mm,
        netRenamer=lambda i, n, v=v: f"{v}_{n}" if n else n,
        refRenamer=lambda i, r, v=v: renumber(r) if v == BOARDS[1] else r,
        inheritDrc=False)
    y += area.GetHeight() + GAP
# Two full-width tabs with mouse bites across the 2 mm gap.
panel.buildTabAnnotationsFixed(0, 2, 5 * mm, 5 * mm, 1 * mm, [])
panel.buildPartitionLineFromBB()
cuts = panel.buildTabsFromAnnotations(0)
panel.makeMouseBites(cuts, 0.5 * mm, 1.0 * mm, offset=0)
panel.makeRailsTb(5 * mm)
panel.addCornerTooling(4, 2.5 * mm, 2.5 * mm, 2 * mm)
box = panel.boardSubstrate.boundingBox()
w, h = box.GetWidth(), box.GetHeight()
# Fiducials on the rails away from the corner tooling holes (JLCPCB: 1 mm, 3.5 mm from the edge, JLCPCB suggests 3.85).
for fx, fy in ((w // 4, 3.5 * mm), (3 * w // 4, 3.5 * mm), (w // 2, h - 3.5 * mm)):
    panel.addFiducial(pcbnew.VECTOR2I(int(box.GetX() + fx), int(box.GetY() + fy)), 1 * mm, 2 * mm)
panel.save()
box = panel.boardSubstrate.boundingBox()
print("panel %.2f x %.2f mm" % (box.GetWidth() / mm, box.GetHeight() / mm))
import subprocess, sys
subprocess.run([sys.executable, str(Path(__file__).with_name("panel_fix_outline.py")), str(OUT)], check=True)
