#!/usr/bin/env python3
"""Build the Joltik V2 logo nameplate as a parametric SolidCraft command script."""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "joltik_logo.json"

PLATE_WIDTH = 98.0
PLATE_HEIGHT = 15.0
THICKNESS = 1.0
POCKET_DEPTH = 0.5
TEXT_SCALE = 1.0

CX = PLATE_WIDTH / 2.0
CY = PLATE_HEIGHT / 2.0

# 11 closed polygonal character pocket loops extracted from Boss-Extrude3 (2)
# in CAD/Joltik2.0 Assembly.sc, mapped to the flat local XY frame (mm, CCW).
LOOPS: dict[str, list[tuple[float, float]]] = {
    "J": [
        (25.6842105263, 5.5230263158),
        (25.6842105263, 11.5),
        (21.3273026316, 11.5),
        (21.3273026316, 9.5),
        (23.1578947368, 9.5),
        (23.1578947368, 6.4539473684),
        (22.4210526316, 5.4539473684),
        (22.4210526316, 7.0789473684),
        (20.1052631579, 7.0789473684),
        (20.1052631579, 3.5),
        (24.0131578947, 3.5),
    ],
    "O_bottom": [
        (30.3157894737, 5.7105263158),
        (29.2631578947, 5.7105263158),
        (29.2631578947, 7.3552631579),
        (26.7368421053, 7.3552631579),
        (26.7368421053, 3.5),
        (31.0822368421, 3.5),
        (32.8421052632, 4.96875),
        (32.8421052632, 7.3552631579),
        (30.3157894737, 7.3552631579),
    ],
    "O_top": [
        (30.3157894737, 7.8552631579),
        (32.8421052632, 7.8552631579),
        (32.8421052632, 11.5),
        (28.4967105263, 11.5),
        (26.7368421053, 10.03125),
        (26.7368421053, 7.8552631579),
        (29.2631578947, 7.8552631579),
        (29.2631578947, 9.5),
        (30.3157894737, 9.5),
    ],
    "L": [
        (39.2072368421, 5.5),
        (36.4210526316, 5.5),
        (36.4210526316, 11.5),
        (33.8947368421, 11.5),
        (33.8947368421, 3.5),
        (39.2072368421, 3.5),
    ],
    "T": [
        (43.7894736842, 9.5),
        (45.4276315789, 9.5),
        (45.4276315789, 11.5),
        (39.625, 11.5),
        (39.625, 9.5),
        (41.2631578947, 9.5),
        (41.2631578947, 3.5),
        (43.7894736842, 3.5),
    ],
    "I": [
        (48.7368421053, 11.5),
        (46.2105263158, 11.5),
        (46.2105263158, 3.5),
        (48.7368421053, 3.5),
    ],
    "K": [
        (52.3157894737, 8.1677631579),
        (52.3157894737, 11.5),
        (49.7894736842, 11.5),
        (49.7894736842, 3.5),
        (52.3157894737, 3.5),
        (52.3157894737, 7.1381578947),
        (53.3684210526, 6.1825657895),
        (53.3684210526, 3.5),
        (55.8947368421, 3.5),
        (55.8947368421, 6.2006578947),
        (54.3717105263, 7.6463815789),
        (55.8947368421, 9.0361842105),
        (55.8947368421, 11.5),
        (53.3684210526, 11.5),
        (53.3684210526, 9.0213815789),
    ],
    "digit_2": [
        (63.4736842105, 5.7105263158),
        (63.4736842105, 6.8684210526),
        (65.5263157895, 6.8684210526),
        (67.0526315789, 8.5164473684),
        (67.0526315789, 11.5),
        (60.9473684211, 11.5),
        (60.9473684211, 9.5),
        (64.5263157895, 9.5),
        (64.5263157895, 8.2368421053),
        (62.4967105263, 8.2368421053),
        (60.9473684211, 6.8684210526),
        (60.9473684211, 3.5),
        (67.0526315789, 3.5),
        (67.0526315789, 5.7105263158),
    ],
    "dot": [
        (70.4210526316, 5.7105263158),
        (68.1052631579, 5.7105263158),
        (68.1052631579, 3.5),
        (70.4210526316, 3.5),
    ],
    "digit_0_bottom": [
        (75.1578947368, 5.5),
        (74.1052631579, 5.5),
        (74.1052631579, 7.25),
        (71.5789473684, 7.25),
        (71.5789473684, 3.5),
        (77.6842105263, 3.5),
        (77.6842105263, 7.25),
        (75.1578947368, 7.25),
    ],
    "digit_0_top": [
        (75.1578947368, 7.75),
        (77.6842105263, 7.75),
        (77.6842105263, 11.5),
        (71.5789473684, 11.5),
        (71.5789473684, 7.75),
        (74.1052631579, 7.75),
        (74.1052631579, 9.5),
        (75.1578947368, 9.5),
    ],
}


def expr_coord(base_expr: str, delta: float) -> str:
    sign = "+" if delta >= 0 else "-"
    return f"{base_expr} {sign} text_scale * {abs(delta):.10f} mm"


def build_commands() -> list[dict]:
    cmds: list[dict] = [
        {
            "command": "parameters.add",
            "params": {
                "name": "plate_width",
                "expression": f"{PLATE_WIDTH} mm",
                "comment": "Overall width matching front plate",
            },
        },
        {
            "command": "parameters.add",
            "params": {
                "name": "plate_height",
                "expression": f"{PLATE_HEIGHT} mm",
                "comment": "Overall nameplate height",
            },
        },
        {
            "command": "parameters.add",
            "params": {
                "name": "thickness",
                "expression": f"{THICKNESS} mm",
                "comment": "Total plate thickness along Z",
            },
        },
        {
            "command": "parameters.add",
            "params": {
                "name": "pocket_depth",
                "expression": f"{POCKET_DEPTH} mm",
                "comment": "Recessed depth of JOLTIK 2.0 lettering",
            },
        },
        {
            "command": "parameters.add",
            "params": {
                "name": "text_scale",
                "expression": f"{TEXT_SCALE}",
                "unit": "",
                "comment": "Logo scale multiplier about plate centre",
            },
        },
        {
            "command": "sketch.create",
            "params": {"plane": "XY", "name": "plate_outline"},
        },
        {
            "command": "sketch.line",
            "params": {
                "points": [
                    [0, 0],
                    [PLATE_WIDTH, 0],
                    [PLATE_WIDTH, PLATE_HEIGHT],
                    [0, PLATE_HEIGHT],
                ],
                "closed": True,
                "connect": True,
                "infer": True,
                "ids": ["edge_bottom", "edge_right", "edge_top", "edge_left"],
            },
        },
        {
            "command": "sketch.dimension",
            "params": {
                "entities": ["edge_bottom"],
                "type": "length",
                "value": "plate_width",
            },
        },
        {
            "command": "sketch.dimension",
            "params": {
                "entities": ["edge_right"],
                "type": "length",
                "value": "plate_height",
            },
        },
        {"command": "sketch.finish", "params": {}},
        {
            "command": "solid.extrude",
            "params": {
                "name": "plate_base",
                "sketch": "plate_outline",
                "distance": "thickness",
                "direction": "positive",
                "operation": "new",
                "body_name": "joltik_logo",
            },
        },
        {
            "command": "construct.plane.offset",
            "params": {
                "base": "XY",
                "offset": "thickness",
                "name": "front_face",
            },
        },
        {
            "command": "sketch.create",
            "params": {"plane": "front_face", "name": "letter_pockets"},
        },
    ]

    for name, pts in LOOPS.items():
        expr_pts = [
            [
                expr_coord("plate_width / 2", x - CX),
                expr_coord("plate_height / 2", y - CY),
            ]
            for x, y in pts
        ]
        cmds.append(
            {
                "command": "sketch.line",
                "params": {
                    "points": expr_pts,
                    "closed": True,
                    "connect": False,
                    "ids": [f"{name}_{i}" for i in range(len(pts))],
                },
            }
        )

    cmds.extend(
        [
            {"command": "sketch.finish", "params": {}},
            {
                "command": "solid.extrude",
                "params": {
                    "name": "pocket_cut",
                    "sketch": "letter_pockets",
                    "distance": "pocket_depth",
                    "direction": "negative",
                    "operation": "cut",
                    "targets": ["joltik_logo"],
                },
            },
        ]
    )

    return cmds


def main() -> None:
    cmds = build_commands()
    OUT.write_text(json.dumps(cmds, indent=2) + "\n")
    print(f"Wrote {len(cmds)} commands to {OUT}")


if __name__ == "__main__":
    main()
