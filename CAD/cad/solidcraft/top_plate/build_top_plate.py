#!/usr/bin/env python3
"""Rebuild the Joltik V2 top plate from measured source loops.

Reads measured_loops.json (local bbox frame, millimetres) and writes
top_plate.json, a SolidCraft command script with named parameters.
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOOPS = json.loads((HERE / "measured_loops.json").read_text())["loops"]

WIDTH = 96.000000
DEPTH = 72.609933
THICKNESS = 1.000000
HOLE_D = 3.000000
HOLE_R = 1.500000

HOLES = [
    (4.000000, 2.483416),
    (4.000000, 35.538721),
    (92.000000, 2.483416),
    (92.000000, 35.538721),
    (26.602865, 49.709933),
    (26.602865, 70.109933),
    (70.502865, 49.709933),
    (70.502865, 70.109933),
    (39.500000, 70.109933),
    (56.500000, 70.109933),
]


def fmt(value: float) -> str:
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text if text else "0"


class Params:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []
        self.by_value: dict[tuple[str, str], str] = {}
        self.names: set[str] = set()

    def add(self, name: str, expression: str, comment: str) -> None:
        if name in self.names:
            raise ValueError(name)
        self.names.add(name)
        self.items.append((name, expression, comment))

    def coord(self, axis: str, value: float) -> str:
        key = (axis, fmt(value))
        if key in self.by_value:
            return self.by_value[key]
        if axis == "x" and abs(value) < 1e-12:
            name = "x0"
        elif axis == "y" and abs(value) < 1e-12:
            name = "y0"
        elif axis == "x" and abs(value - WIDTH) < 1e-9:
            name = "width"
        elif axis == "y" and abs(value - DEPTH) < 1e-9:
            name = "depth"
        else:
            name = f"{axis}_{fmt(value).replace('.', '_').replace('-', 'm')}"
        if name not in self.names:
            self.add(name, f"{fmt(value)} mm", f"Measured {axis.upper()} station, mm")
        self.by_value[key] = name
        return name


def is_hole_loop(loop: dict) -> bool:
    if loop["n"] != 2:
        return False
    edges = loop["edges"]
    if any(edge["kind"] != "arc" or not edge["cyl"] for edge in edges):
        return False
    return all(abs(edge["cyl"]["r"] - HOLE_R) < 1e-6 for edge in edges)


def hole_centre(loop: dict) -> tuple[float, float]:
    cyl = loop["edges"][0]["cyl"]
    return cyl["cx"], cyl["cy"]


def main() -> None:
    params = Params()
    params.add("width", "96 mm", "Measured overall X, mm")
    params.add("depth", "72.609933 mm", "Measured overall Y, mm")
    params.add("thickness", "1 mm", "Measured sheet thickness, mm")
    params.add("hole_d", "3 mm", "Measured through-hole diameter, mm")
    params.add("x0", "0 mm", "Local origin X")
    params.add("y0", "0 mm", "Local origin Y")
    params.by_value[("x", "0")] = "x0"
    params.by_value[("y", "0")] = "y0"
    params.by_value[("x", "96")] = "width"
    params.by_value[("y", fmt(DEPTH))] = "depth"

    commands: list[dict] = []

    def xy(point: list[float]) -> list[str]:
        return [params.coord("x", point[0]), params.coord("y", point[1])]

    outer = next(loop for loop in LOOPS if loop["n"] == 22)
    opening = next(loop for loop in LOOPS if loop["n"] == 40)
    slot = next(loop for loop in LOOPS if loop["n"] == 8)
    holes = [loop for loop in LOOPS if is_hole_loop(loop)]
    if len(holes) != 10:
        raise SystemExit(f"expected 10 hole loops, got {len(holes)}")

    # Force parameter creation for every drawn coordinate before emitting commands.
    for loop in (outer, opening, slot):
        for edge in loop["edges"]:
            xy(edge["start"])
            xy(edge["end"])
            xy(edge["mid"])
    for cx, cy in HOLES:
        params.coord("x", cx)
        params.coord("y", cy)

    for name, expression, comment in params.items:
        commands.append(
            {
                "command": "parameters.add",
                "params": {"name": name, "expression": expression, "comment": comment},
            }
        )
    for name in ("width", "depth", "thickness", "hole_d"):
        commands.append({"command": "parameters.favorite", "params": {"name": name}})

    commands.append({"command": "sketch.create", "params": {"plane": "XY", "name": "TopPlateSketch"}})

    line_ids: list[tuple[str, list[float], list[float]]] = []
    line_n = 0

    def add_loop(loop: dict) -> None:
        nonlocal line_n
        for edge in loop["edges"]:
            start = xy(edge["start"])
            end = xy(edge["end"])
            if edge["kind"] == "line":
                commands.append(
                    {
                        "command": "sketch.line",
                        "params": {"points": [start, end], "infer": False},
                    }
                )
                line_n += 1
                line_ids.append((f"l{line_n}", edge["start"], edge["end"]))
            else:
                commands.append(
                    {
                        "command": "sketch.arc.three_point",
                        "params": {
                            "start": start,
                            "end": end,
                            "through": xy(edge["mid"]),
                        },
                    }
                )

    add_loop(outer)
    add_loop(opening)
    add_loop(slot)

    circle_n = 0
    for cx, cy in HOLES:
        commands.append(
            {
                "command": "sketch.circle.center",
                "params": {
                    "center": [params.coord("x", cx), params.coord("y", cy)],
                    "diameter": "hole_d",
                },
            }
        )
        circle_n += 1

    for lid, start, end in line_ids:
        if abs(start[1] - end[1]) < 1e-9:
            commands.append({"command": "sketch.constraint.horizontal", "params": {"line": lid}})
        elif abs(start[0] - end[0]) < 1e-9:
            commands.append({"command": "sketch.constraint.vertical", "params": {"line": lid}})

    commands.append(
        {
            "command": "sketch.dimension",
            "params": {"entities": ["l2"], "value": "width", "driven": True},
        }
    )
    commands.append({"command": "sketch.finish", "params": {}})
    commands.append(
        {
            "command": "solid.extrude",
            "params": {
                "distance": "thickness",
                "name": "TopPlate",
                "body_name": "top_plate",
            },
        }
    )
    commands.append({"command": "body.rename", "params": {"body": "top_plate", "name": "top_plate"}})
    commands.append({"command": "sketch.solve", "params": {"sketch": "TopPlateSketch"}})
    commands.append({"command": "document.inspect", "params": {"measure": True}})

    out = HERE / "top_plate.json"
    out.write_text(json.dumps({"commands": commands}, indent=2) + "\n")
    print(f"wrote {out} ({len(commands)} commands, {len(params.items)} parameters)")


if __name__ == "__main__":
    main()
