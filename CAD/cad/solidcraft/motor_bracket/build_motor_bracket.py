#!/usr/bin/env python3
"""Generate the motor-bracket SolidCraft command script from measured parameters."""

from __future__ import annotations

import json
import math
from pathlib import Path

OUT = Path(__file__).with_name("motor_bracket.json")

# Measured from assembly body Скругление3. Do not invent replacements.
WIDTH = 20.0
DEPTH = 30.567321792812436
HEIGHT = 15.0
FLANGE_T = 3.0
AXIS_Z = 6.0
BORE_R = 8.066666666666667
WALL = 2.95
CENTER_GAP = 0.633333333333333
CEILING_Z = 12.05
HOLE_D = 2.5
HOLE_INSET_X = 3.25
HOLE_INSET_Y = 2.375633043443
FILLET_R = 1.0
HOLE_FILLET_R = 0.2


def profile_points() -> dict[str, tuple[float, float]]:
    outer_r = BORE_R + WALL
    cy_l = DEPTH / 2.0 - CENTER_GAP / 2.0
    cy_r = DEPTH / 2.0 + CENTER_GAP / 2.0
    dy_out_flange = math.sqrt(outer_r**2 - (AXIS_Z - FLANGE_T) ** 2)
    dy_out_top = math.sqrt(outer_r**2 - (HEIGHT - AXIS_Z) ** 2)
    dy_in_bot = math.sqrt(BORE_R**2 - AXIS_Z**2)
    dy_in_ceil = math.sqrt(BORE_R**2 - (CEILING_Z - AXIS_Z) ** 2)
    return {
        "cy_l": (cy_l, AXIS_Z),
        "cy_r": (cy_r, AXIS_Z),
        "ol_flange": (cy_r - dy_out_flange, FLANGE_T),
        "or_flange": (cy_l + dy_out_flange, FLANGE_T),
        "ol_top": (cy_r - dy_out_top, HEIGHT),
        "or_top": (cy_l + dy_out_top, HEIGHT),
        "il_bot": (cy_r - dy_in_bot, 0.0),
        "ir_bot": (cy_l + dy_in_bot, 0.0),
        "il_ceil": (cy_r - dy_in_ceil, CEILING_Z),
        "ir_ceil": (cy_l + dy_in_ceil, CEILING_Z),
        "outer_r": (outer_r, 0.0),
    }


def arc_mid(
    center: tuple[float, float],
    start: tuple[float, float],
    end: tuple[float, float],
    clockwise: bool,
) -> tuple[float, float]:
    cx, cy = center
    a0 = math.atan2(start[1] - cy, start[0] - cx)
    a1 = math.atan2(end[1] - cy, end[0] - cx)
    if clockwise:
        sweep = (a0 - a1) % (2.0 * math.pi)
        amid = a0 - sweep / 2.0
    else:
        sweep = (a1 - a0) % (2.0 * math.pi)
        amid = a0 + sweep / 2.0
    radius = math.hypot(start[0] - cx, start[1] - cy)
    return (cx + radius * math.cos(amid), cy + radius * math.sin(amid))


def side_outline_picks(p: dict[str, tuple[float, float]]) -> list[list[float]]:
    left_inner = arc_mid(p["cy_r"], p["il_bot"], p["il_ceil"], True)
    right_inner = arc_mid(p["cy_l"], p["ir_ceil"], p["ir_bot"], True)
    right_outer = arc_mid(p["cy_l"], p["or_flange"], p["or_top"], False)
    left_outer = arc_mid(p["cy_r"], p["ol_top"], p["ol_flange"], False)
    yz = [
        (p["il_bot"][0] / 2.0, 0.0),
        left_inner,
        (DEPTH / 2.0, CEILING_Z),
        right_inner,
        ((p["ir_bot"][0] + DEPTH) / 2.0, 0.0),
        (DEPTH, FLANGE_T / 2.0),
        ((p["or_flange"][0] + DEPTH) / 2.0, FLANGE_T),
        right_outer,
        (DEPTH / 2.0, HEIGHT),
        left_outer,
        (p["ol_flange"][0] / 2.0, FLANGE_T),
        (0.0, FLANGE_T / 2.0),
    ]
    picks: list[list[float]] = []
    for x in (0.0, WIDTH):
        for y, z in yz:
            picks.append([x, y, z])
    return picks


def hole_centres() -> list[tuple[float, float]]:
    return [
        (HOLE_INSET_X, HOLE_INSET_Y),
        (HOLE_INSET_X, DEPTH - HOLE_INSET_Y),
        (WIDTH - HOLE_INSET_X, HOLE_INSET_Y),
        (WIDTH - HOLE_INSET_X, DEPTH - HOLE_INSET_Y),
    ]


def commands() -> list[dict]:
    p = profile_points()
    cmds: list[dict] = [
        {"command": "parameters.add", "params": {"name": "width", "expression": f"{WIDTH} mm", "comment": "Extrusion width along the motor axis"}},
        {"command": "parameters.add", "params": {"name": "depth", "expression": f"{DEPTH} mm", "comment": "Overall span across the flanges"}},
        {"command": "parameters.add", "params": {"name": "height", "expression": f"{HEIGHT} mm", "comment": "Overall height"}},
        {"command": "parameters.add", "params": {"name": "flange_t", "expression": f"{FLANGE_T} mm", "comment": "Mounting flange thickness"}},
        {"command": "parameters.add", "params": {"name": "axis_z", "expression": f"{AXIS_Z} mm", "comment": "Cradle axis height above the mounting face"}},
        {"command": "parameters.add", "params": {"name": "bore_r", "expression": f"{BORE_R} mm", "comment": "Motor bore radius"}},
        {"command": "parameters.add", "params": {"name": "wall", "expression": f"{WALL} mm", "comment": "Cradle wall thickness"}},
        {"command": "parameters.add", "params": {"name": "center_gap", "expression": f"{CENTER_GAP} mm", "comment": "Distance between the two cradle centres"}},
        {"command": "parameters.add", "params": {"name": "ceiling_z", "expression": f"{CEILING_Z} mm", "comment": "Inner ceiling height"}},
        {"command": "parameters.add", "params": {"name": "hole_d", "expression": f"{HOLE_D} mm", "comment": "Mounting hole diameter"}},
        {"command": "parameters.add", "params": {"name": "hole_inset_x", "expression": f"{HOLE_INSET_X} mm", "comment": "Hole inset from each X side"}},
        {"command": "parameters.add", "params": {"name": "hole_inset_y", "expression": f"{HOLE_INSET_Y} mm", "comment": "Hole inset from each Y end"}},
        {"command": "parameters.add", "params": {"name": "fillet_r", "expression": f"{FILLET_R} mm", "comment": "Profile and edge fillet radius"}},
        {"command": "parameters.add", "params": {"name": "hole_fillet_r", "expression": f"{HOLE_FILLET_R} mm", "comment": "Top hole-edge fillet radius"}},
        {"command": "parameters.add", "params": {"name": "outer_r", "expression": "bore_r + wall", "comment": "Outer cradle radius"}},
        {"command": "sketch.create", "params": {"plane": "YZ", "name": "BracketProfile"}},
        # Outer and inner loop as one closed profile. Sketch x = Y, sketch y = Z.
        {"command": "sketch.line", "params": {"points": [[0.0, 0.0], [p["il_bot"][0], 0.0]]}},
        {"command": "sketch.arc.center_point", "params": {"center": list(p["cy_r"]), "start": list(p["il_bot"]), "end": list(p["il_ceil"]), "clockwise": True}},
        {"command": "sketch.line", "params": {"points": [list(p["il_ceil"]), list(p["ir_ceil"])]}},
        {"command": "sketch.arc.center_point", "params": {"center": list(p["cy_l"]), "start": list(p["ir_ceil"]), "end": list(p["ir_bot"]), "clockwise": True}},
        {"command": "sketch.line", "params": {"points": [[p["ir_bot"][0], 0.0], [DEPTH, 0.0], [DEPTH, FLANGE_T], [p["or_flange"][0], FLANGE_T]]}},
        {"command": "sketch.arc.center_point", "params": {"center": list(p["cy_l"]), "start": list(p["or_flange"]), "end": list(p["or_top"]), "clockwise": False}},
        {"command": "sketch.line", "params": {"points": [list(p["or_top"]), list(p["ol_top"])]}},
        {"command": "sketch.arc.center_point", "params": {"center": list(p["cy_r"]), "start": list(p["ol_top"]), "end": list(p["ol_flange"]), "clockwise": False}},
        {"command": "sketch.line", "params": {"points": [[p["ol_flange"][0], FLANGE_T], [0.0, FLANGE_T], [0.0, 0.0]]}},
        {"command": "sketch.constraint.horizontal", "params": {"line": "l1"}},
        {"command": "sketch.constraint.horizontal", "params": {"line": "l2"}},
        {"command": "sketch.constraint.horizontal", "params": {"line": "l3"}},
        {"command": "sketch.constraint.horizontal", "params": {"line": "l5"}},
        {"command": "sketch.constraint.horizontal", "params": {"line": "l6"}},
        {"command": "sketch.constraint.horizontal", "params": {"line": "l7"}},
        {"command": "sketch.constraint.vertical", "params": {"line": "l4"}},
        {"command": "sketch.constraint.vertical", "params": {"line": "l8"}},
        {"command": "sketch.constraint.coincident", "params": {"a": "l1.start", "b": "origin"}},
        {"command": "sketch.constraint.coincident", "params": {"a": "l8.end", "b": "origin"}},
        {"command": "sketch.constraint.coincident", "params": {"a": "a2.end", "b": "x"}},
        {"command": "sketch.dimension", "params": {"entities": ["a1"], "type": "radius", "value": "bore_r"}},
        {"command": "sketch.dimension", "params": {"entities": ["a2"], "type": "radius", "value": "bore_r"}},
        {"command": "sketch.dimension", "params": {"entities": ["a3"], "type": "radius", "value": "outer_r"}},
        {"command": "sketch.dimension", "params": {"entities": ["a4"], "type": "radius", "value": "outer_r"}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", "a1.center"], "type": "horizontal", "value": "depth/2 + center_gap/2"}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", "a1.center"], "type": "vertical", "value": "axis_z"}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", "a2.center"], "type": "horizontal", "value": "depth/2 - center_gap/2"}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", "a2.center"], "type": "vertical", "value": "axis_z"}},
        {"command": "sketch.dimension", "params": {"entities": ["l8"], "type": "length", "value": "flange_t"}},
        {"command": "sketch.dimension", "params": {"entities": ["l4"], "type": "length", "value": "flange_t"}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", "l3.end"], "type": "horizontal", "value": "depth"}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", "l2.start"], "type": "vertical", "value": "ceiling_z"}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", "l6.start"], "type": "vertical", "value": "height"}},
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"distance": "width", "name": "BracketExtrude", "body_name": "motor_bracket"}},
        {"command": "sketch.create", "params": {"plane": "XY", "name": "HolePoints", "offset": "flange_t"}},
        {"command": "sketch.point", "params": {"point": ["hole_inset_x", "hole_inset_y"]}},
        {"command": "sketch.point", "params": {"point": ["hole_inset_x", "depth - hole_inset_y"]}},
        {"command": "sketch.point", "params": {"point": ["width - hole_inset_x", "hole_inset_y"]}},
        {"command": "sketch.point", "params": {"point": ["width - hole_inset_x", "depth - hole_inset_y"]}},
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.hole", "params": {"sketch": "HolePoints", "diameter": "hole_d", "name": "MountHoles"}},
        {
            "command": "solid.fillet",
            "params": {
                "name": "SideOutlineRounds",
                "radius": "fillet_r",
                "body": "motor_bracket",
                "edges": side_outline_picks(p),
            },
        },
        {
            "command": "solid.fillet",
            "params": {
                "name": "ProfileRounds",
                "radius": "fillet_r",
                "body": "motor_bracket",
                "edges": [
                    [WIDTH / 2.0, p["ol_flange"][0], FLANGE_T],
                    [WIDTH / 2.0, p["or_flange"][0], FLANGE_T],
                    [WIDTH / 2.0, p["or_top"][0], HEIGHT],
                    [WIDTH / 2.0, p["ol_top"][0], HEIGHT],
                    [WIDTH / 2.0, p["il_bot"][0], 0.0],
                    [WIDTH / 2.0, p["ir_bot"][0], 0.0],
                    [WIDTH / 2.0, 0.0, FLANGE_T],
                    [WIDTH / 2.0, DEPTH, FLANGE_T],
                    [WIDTH / 2.0, 0.0, 0.0],
                    [WIDTH / 2.0, DEPTH, 0.0],
                ],
            },
        },
        {
            "command": "solid.fillet",
            "params": {
                "name": "HoleRounds",
                "radius": "hole_fillet_r",
                "body": "motor_bracket",
                "edges": [[cx - HOLE_D / 2.0, cy, FLANGE_T] for cx, cy in hole_centres()],
            },
        },
    ]
    return cmds


def main() -> None:
    script = {"commands": commands()}
    OUT.write_text(json.dumps(script, indent=2) + "\n", encoding="utf-8")
    pts = profile_points()
    print(f"wrote {OUT}")
    for k, v in pts.items():
        print(f"  {k}: {v}")
    print("side picks", len(side_outline_picks(pts)))
    for pick in side_outline_picks(pts):
        print(" ", pick)


if __name__ == "__main__":
    main()
