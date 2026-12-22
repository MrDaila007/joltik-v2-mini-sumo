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
from shapely.geometry import LineString, box
import pcbnew

ROOT = Path(os.environ.get("PCB_ROOT", Path(__file__).resolve().parents[1]))
OUT = ROOT / "panel" / "MiniSumo_panel.kicad_pcb"
BOARDS = ["TA6586", "DRV8874"]
GAP = 4 * mm  # the SW1 knob courtyard reaches 3.6 mm past the board edge
TAB = 5 * mm
TABS = (16 * mm, 54 * mm)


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
# Rails one GAP away from the boards; every board edge is joined to its neighbour only by two 5 mm tabs.
# Tab centres (mm from the board left edge) keep clear of the DRV8874/TA6586 power switch (x 64-80).
x0, top, x1, _ = panel.substrates[0].bounds()
_, lower, _, bottom = panel.substrates[1].bounds()
upper = panel.substrates[0].bounds()[3]
RAIL = 5 * mm
for y0 in (top - GAP - RAIL, bottom + GAP):
    panel.appendSubstrate(box(x0, y0, x1, y0 + RAIL))
cuts = []
# (gap start, gap end, board edges inside that gap that get mouse bites)
for y0, y1, edges in ((top - GAP, top, [top]), (upper, lower, [upper, lower]), (bottom, bottom + GAP, [bottom])):
    for cx in TABS:
        left, right = x0 + cx - TAB / 2, x0 + cx + TAB / 2
        panel.appendSubstrate(box(left, y0 - 1000, right, y1 + 1000))  # 1 um overlap so the union merges
        cuts += [LineString([(left, e), (right, e)]) for e in edges]
panel.makeMouseBites(cuts, 0.5 * mm, 1.0 * mm, offset=0, prolongation=0)
panel.addCornerTooling(4, 2.5 * mm, 2.5 * mm, 2 * mm)
box = panel.boardSubstrate.boundingBox()
w, h = box.GetWidth(), box.GetHeight()
# Fiducials on the rails away from the corner tooling holes (JLCPCB: 1 mm, 3.5 mm from the edge, JLCPCB suggests 3.85).
for fx, fy in ((w // 4, 3.5 * mm), (3 * w // 4, 3.5 * mm), (w // 2, h - 3.5 * mm)):
    panel.addFiducial(pcbnew.VECTOR2I(int(box.GetX() + fx), int(box.GetY() + fy)), 1 * mm, 2 * mm)
panel.save()
box = panel.boardSubstrate.boundingBox()
print("panel %.2f x %.2f mm" % (box.GetWidth() / mm, box.GetHeight() / mm))
