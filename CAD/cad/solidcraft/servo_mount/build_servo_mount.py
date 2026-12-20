#!/usr/bin/env python3
"""Generate the parametric servo-mount SolidCraft command script."""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).with_name("servo_mount.json")

# Measured from Cut-Extrude2 in CAD/Joltik2.0 Assembly.sc.
WIDTH = 48.9
DEPTH = 25.4
HEIGHT = 18.0
TAB_LEN = 5.0
TAB_DEPTH = 5.0
TAB_T = 2.0
WALL_X = 3.0
FLOOR_T = 2.0
ROOF_T = 2.0
BACK_WALL_THICK = 7.0
MID_WALL_THICK = 5.0
MIN_WALL_THICK = 3.0

POCKET_X1 = 12.960391387231
POCKET_X2 = 29.157080790962
POCKET_X3 = 35.9

OUTER_TOP_R = 5.0
FILLET_R = 1.0

TAB_HOLE_D = 3.0
TAB_HOLE_INSET_X = 2.5
TAB_HOLE_INSET_Y = 2.5

SLOT_X_MIN = 8.649822849440
SLOT_Y_MIN = 4.340614686020
SLOT_W = 8.0
SLOT_H = 3.0

CS_HOLE_D = 2.5
CS_D = 5.5
CS_ANGLE_DEG = 90.0
CS1_X = 10.151948870878
CS2_X = 38.652170155198
CS_Z = 8.978962975524

SERVO_BORE_X = 18.852059513039
SERVO_BORE_Z = 9.0
SERVO_BORE_R = 6.079217225539

BIG_BORE_X = 24.852059513039
BIG_BORE_Z = 9.0
BIG_BORE_D = 5.6

CB_HOLE_D = 3.0
CB_D = 6.0
CB_DEPTH = 2.0
CB_X = 32.527080790962
CB_Z = 8.978962975524


def param(name: str, expr: str, comment: str) -> dict:
    return {
        "command": "parameters.add",
        "params": {"name": name, "expression": expr, "comment": comment},
    }


def constrained_rect_xy(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    x0_expr: str | None,
    y0_expr: str | None,
    w_expr: str,
    h_expr: str,
    line_base: int = 1,
) -> list[dict]:
    """Add a two-point rectangle on XY and constrain it fully (dof 0)."""
    lb = line_base
    cmds = [
        {"command": "sketch.rectangle.two_point", "params": {"p0": [x0, y0], "p1": [x1, y1]}},
    ]
    if x0_expr is not None:
        cmds.append({"command": "sketch.dimension", "params": {"entities": ["origin", f"l{lb}.start"], "type": "horizontal", "value": x0_expr}})
    if y0_expr is not None:
        cmds.append({"command": "sketch.dimension", "params": {"entities": ["origin", f"l{lb}.start"], "type": "vertical", "value": y0_expr}})
    cmds.extend([
        {"command": "sketch.dimension", "params": {"entities": [f"l{lb}"], "type": "length", "value": w_expr}},
        {"command": "sketch.dimension", "params": {"entities": [f"l{lb+1}"], "type": "length", "value": h_expr}},
    ])
    return cmds


def constrained_rect_xz(
    x0: float,
    z0: float,
    x1: float,
    z1: float,
    x0_expr: str,
    z0_expr: str,
    w_expr: str,
    h_expr: str,
    line_base: int = 1,
) -> list[dict]:
    """Add a two-point rectangle on XZ (sketch x=+X, y=-Z) and constrain it (dof 0)."""
    # p0 at (x0, -z1), p1 at (x1, -z0) keeps sketch y increasing upward from -z1 to -z0.
    lb = line_base
    return [
        {"command": "sketch.rectangle.two_point", "params": {"p0": [x0, -z1], "p1": [x1, -z0]}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", f"l{lb}.start"], "type": "horizontal", "value": x0_expr}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", f"l{lb}.end"], "type": "vertical", "value": f"-({z1_expr if False else z0_expr})"}},
        {"command": "sketch.dimension", "params": {"entities": [f"l{lb}"], "type": "length", "value": w_expr}},
        {"command": "sketch.dimension", "params": {"entities": [f"l{lb+1}"], "type": "length", "value": h_expr}},
    ]


def constrained_rect_xz_clean(
    x0: float,
    z0: float,
    x1: float,
    z1: float,
    x0_expr: str,
    z1_expr: str,
    w_expr: str,
    h_expr: str,
    line_base: int = 1,
) -> list[dict]:
    """Add a two-point rectangle on XZ (sketch x=+X, y=-Z) constrained to (x0, -z1)."""
    lb = line_base
    return [
        {"command": "sketch.rectangle.two_point", "params": {"p0": [x0, -z1], "p1": [x1, -z0]}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", f"l{lb}.start"], "type": "horizontal", "value": x0_expr}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", f"l{lb}.start"], "type": "vertical", "value": z1_expr}},
        {"command": "sketch.dimension", "params": {"entities": [f"l{lb}"], "type": "length", "value": w_expr}},
        {"command": "sketch.dimension", "params": {"entities": [f"l{lb+1}"], "type": "length", "value": h_expr}},
    ]


def constrained_point(pid: str, x_expr: str, y_expr: str) -> list[dict]:
    return [
        {"command": "sketch.dimension", "params": {"entities": ["origin", pid], "type": "horizontal", "value": x_expr}},
        {"command": "sketch.dimension", "params": {"entities": ["origin", pid], "type": "vertical", "value": y_expr}},
    ]


def commands() -> list[dict]:
    x_body_min = TAB_LEN
    x_body_max = WIDTH - TAB_LEN
    x_cav_min = TAB_LEN + WALL_X
    x_cav_max = WIDTH - TAB_LEN - WALL_X

    cmds: list[dict] = [
        # Overall dimensions
        param("width", f"{WIDTH} mm", "Overall width including mounting tabs"),
        param("depth", f"{DEPTH} mm", "Overall depth from front opening to outer back face"),
        param("height", f"{HEIGHT} mm", "Overall height from mounting face"),
        # Tabs and housing walls
        param("tab_len", f"{TAB_LEN} mm", "Mounting tab overhang in X on each side"),
        param("tab_depth", f"{TAB_DEPTH} mm", "Mounting tab span in Y"),
        param("tab_t", f"{TAB_T} mm", "Mounting tab thickness"),
        param("wall_x", f"{WALL_X} mm", "Side wall thickness"),
        param("floor_t", f"{FLOOR_T} mm", "Floor thickness"),
        param("roof_t", f"{ROOF_T} mm", "Roof thickness"),
        # Stepped back wall thicknesses and X boundaries
        param("back_wall_thick", f"{BACK_WALL_THICK} mm", "Thick outer back wall section"),
        param("mid_wall_thick", f"{MID_WALL_THICK} mm", "Middle stepped back wall section"),
        param("min_wall_thick", f"{MIN_WALL_THICK} mm", "Thinnest center back wall section"),
        param("pocket_x1", f"{POCKET_X1} mm", "Left X boundary of deep center pocket"),
        param("pocket_x2", f"{POCKET_X2} mm", "Step X boundary between deep and shallow pockets"),
        param("pocket_x3", f"{POCKET_X3} mm", "Right X boundary of shallow pocket"),
        # Fillets
        param("outer_top_r", f"{OUTER_TOP_R} mm", "Outer top longitudinal corner fillet radius"),
        param("fillet_r", f"{FILLET_R} mm", "Tabs, inner cavity, and floor slot corner fillet radius"),
        # Mounting tab holes
        param("tab_hole_d", f"{TAB_HOLE_D} mm", "Mounting tab through-hole diameter"),
        param("tab_hole_inset_x", f"{TAB_HOLE_INSET_X} mm", "Mounting tab hole inset from X edges"),
        param("tab_hole_inset_y", f"{TAB_HOLE_INSET_Y} mm", "Mounting tab hole inset from Y edges"),
        # Floor rounded slot
        param("slot_x_min", f"{SLOT_X_MIN} mm", "Floor slot left edge X"),
        param("slot_y_min", f"{SLOT_Y_MIN} mm", "Floor slot front edge Y"),
        param("slot_w", f"{SLOT_W} mm", "Floor slot width in X"),
        param("slot_h", f"{SLOT_H} mm", "Floor slot span in Y"),
        # Back-wall countersunk holes
        param("cs_hole_d", f"{CS_HOLE_D} mm", "Countersunk mounting hole through diameter"),
        param("cs_d", f"{CS_D} mm", "Countersink outer diameter"),
        param("cs_angle", f"{CS_ANGLE_DEG} deg", "Countersink included angle"),
        param("cs1_x", f"{CS1_X} mm", "Left countersunk hole X"),
        param("cs2_x", f"{CS2_X} mm", "Right countersunk hole X"),
        param("cs_z", f"{CS_Z} mm", "Countersunk holes Z height"),
        # Servo shaft bore and adjacent bore
        param("servo_bore_x", f"{SERVO_BORE_X} mm", "Servo bore center X"),
        param("servo_bore_z", f"{SERVO_BORE_Z} mm", "Servo bore center Z"),
        param("servo_bore_r", f"{SERVO_BORE_R} mm", "Servo bore radius"),
        param("big_bore_x", f"{BIG_BORE_X} mm", "Adjacent 5.6 mm bore center X"),
        param("big_bore_z", f"{BIG_BORE_Z} mm", "Adjacent 5.6 mm bore center Z"),
        param("big_bore_d", f"{BIG_BORE_D} mm", "Adjacent bore diameter"),
        # Counterbored hole
        param("cb_hole_d", f"{CB_HOLE_D} mm", "Counterbored hole through diameter"),
        param("cb_d", f"{CB_D} mm", "Counterbore diameter"),
        param("cb_depth", f"{CB_DEPTH} mm", "Counterbore depth from inner face Y=20.4"),
        param("cb_x", f"{CB_X} mm", "Counterbored hole X"),
        param("cb_z", f"{CB_Z} mm", "Counterbored hole Z height"),

        # 1. Main body block on XZ, extruded +Y by depth
        {"command": "sketch.create", "params": {"plane": "XZ", "name": "MainBodyProfile"}},
        *constrained_rect_xz_clean(
            x_body_min, 0.0, x_body_max, HEIGHT,
            "tab_len", "height", "width - 2 * tab_len", "height",
        ),
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": "MainBodyProfile", "distance": "depth", "name": "MainBodyExtrude", "body_name": "servo_mount"}},

        # 2. Four mounting tabs on XY, joined upward by tab_t
        {"command": "sketch.create", "params": {"plane": "XY", "name": "MountingTabsProfile"}},
        *constrained_rect_xy(0.0, 0.0, TAB_LEN, TAB_DEPTH, None, None, "tab_len", "tab_depth", line_base=1),
        *constrained_rect_xy(0.0, DEPTH - TAB_DEPTH, TAB_LEN, DEPTH, None, "depth - tab_depth", "tab_len", "tab_depth", line_base=5),
        *constrained_rect_xy(WIDTH - TAB_LEN, 0.0, WIDTH, TAB_DEPTH, "width - tab_len", None, "tab_len", "tab_depth", line_base=9),
        *constrained_rect_xy(WIDTH - TAB_LEN, DEPTH - TAB_DEPTH, WIDTH, DEPTH, "width - tab_len", "depth - tab_depth", "tab_len", "tab_depth", line_base=13),
        {"command": "sketch.constraint.coincident", "params": {"a": "l5.start", "b": "y"}},
        {"command": "sketch.constraint.coincident", "params": {"a": "l9.start", "b": "x"}},
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": "MountingTabsProfile", "distance": "tab_t", "operation": "join", "targets": ["servo_mount"], "name": "MountingTabsExtrude"}},

        # 3. Main inner cavity cut from front Y=0 to depth - back_wall_thick
        {"command": "sketch.create", "params": {"plane": "XZ", "name": "MainCavityProfile"}},
        *constrained_rect_xz_clean(
            x_cav_min, FLOOR_T, x_cav_max, HEIGHT - ROOF_T,
            "tab_len + wall_x", "height - roof_t", "width - 2 * (tab_len + wall_x)", "height - floor_t - roof_t",
        ),
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": "MainCavityProfile", "distance": "depth - back_wall_thick", "operation": "cut", "targets": ["servo_mount"], "name": "MainCavityCut"}},

        # 4. Deep center pocket cut from front Y=0 to depth - min_wall_thick
        {"command": "sketch.create", "params": {"plane": "XZ", "name": "DeepPocketProfile"}},
        *constrained_rect_xz_clean(
            POCKET_X1, FLOOR_T, POCKET_X2, HEIGHT - ROOF_T,
            "pocket_x1", "height - roof_t", "pocket_x2 - pocket_x1", "height - floor_t - roof_t",
        ),
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": "DeepPocketProfile", "distance": "depth - min_wall_thick", "operation": "cut", "targets": ["servo_mount"], "name": "DeepPocketCut"}},

        # 5. Shallow right pocket cut from front Y=0 to depth - mid_wall_thick
        {"command": "sketch.create", "params": {"plane": "XZ", "name": "ShallowPocketProfile"}},
        *constrained_rect_xz_clean(
            POCKET_X2, FLOOR_T, POCKET_X3, HEIGHT - ROOF_T,
            "pocket_x2", "height - roof_t", "pocket_x3 - pocket_x2", "height - floor_t - roof_t",
        ),
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": "ShallowPocketProfile", "distance": "depth - mid_wall_thick", "operation": "cut", "targets": ["servo_mount"], "name": "ShallowPocketCut"}},

        # 6. Floor rounded-rectangle slot cut through Z=0..floor_t
        {"command": "sketch.create", "params": {"plane": "XY", "name": "FloorSlotProfile"}},
        *constrained_rect_xy(
            SLOT_X_MIN, SLOT_Y_MIN, SLOT_X_MIN + SLOT_W, SLOT_Y_MIN + SLOT_H,
            "slot_x_min", "slot_y_min", "slot_w", "slot_h",
        ),
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": "FloorSlotProfile", "distance": "floor_t", "operation": "cut", "targets": ["servo_mount"], "name": "FloorSlotCut"}},

        # 7. Servo bore cut from back face Y=depth toward front (-Y), through back_wall_thick (cuts crescent into X=12.96 step)
        {"command": "sketch.create", "params": {"plane": "XZ", "offset": "depth", "name": "ServoBoreProfile"}},
        {"command": "sketch.circle.center", "params": {"center": [SERVO_BORE_X, -SERVO_BORE_Z], "radius": SERVO_BORE_R}},
        {"command": "sketch.dimension", "params": {"entities": ["c1"], "type": "radius", "value": "servo_bore_r"}},
        *constrained_point("c1.center", "servo_bore_x", "servo_bore_z"),
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": "ServoBoreProfile", "distance": "-back_wall_thick", "operation": "cut", "targets": ["servo_mount"], "name": "ServoBoreCut"}},

        # 8. Adjacent 5.6 mm bore cut from back face Y=depth toward front (-Y)
        {"command": "sketch.create", "params": {"plane": "XZ", "offset": "depth", "name": "AdjacentBoreProfile"}},
        {"command": "sketch.circle.center", "params": {"center": [BIG_BORE_X, -BIG_BORE_Z], "radius": BIG_BORE_D / 2.0}},
        {"command": "sketch.dimension", "params": {"entities": ["c1"], "type": "diameter", "value": "big_bore_d"}},
        *constrained_point("c1.center", "big_bore_x", "big_bore_z"),
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.extrude", "params": {"sketch": "AdjacentBoreProfile", "distance": "-min_wall_thick", "operation": "cut", "targets": ["servo_mount"], "name": "AdjacentBoreCut"}},

        # 9. Four mounting tab holes (Z-axis)
        {"command": "sketch.create", "params": {"plane": "XY", "offset": "tab_t", "name": "TabHolePoints"}},
        {"command": "sketch.point", "params": {"point": [TAB_HOLE_INSET_X, TAB_HOLE_INSET_Y]}},
        *constrained_point("p1", "tab_hole_inset_x", "tab_hole_inset_y"),
        {"command": "sketch.point", "params": {"point": [TAB_HOLE_INSET_X, DEPTH - TAB_HOLE_INSET_Y]}},
        *constrained_point("p2", "tab_hole_inset_x", "depth - tab_hole_inset_y"),
        {"command": "sketch.point", "params": {"point": [WIDTH - TAB_HOLE_INSET_X, TAB_HOLE_INSET_Y]}},
        *constrained_point("p3", "width - tab_hole_inset_x", "tab_hole_inset_y"),
        {"command": "sketch.point", "params": {"point": [WIDTH - TAB_HOLE_INSET_X, DEPTH - TAB_HOLE_INSET_Y]}},
        *constrained_point("p4", "width - tab_hole_inset_x", "depth - tab_hole_inset_y"),
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.hole", "params": {"sketch": "TabHolePoints", "diameter": "tab_hole_d", "depth": "tab_t", "targets": ["servo_mount"], "name": "TabMountHoles"}},

        # 10. Two countersunk holes from outer back face Y=depth (-Y)
        {"command": "sketch.create", "params": {"plane": "XZ", "offset": "depth", "name": "CountersunkHolePoints"}},
        {"command": "sketch.point", "params": {"point": [CS1_X, -CS_Z]}},
        *constrained_point("p1", "cs1_x", "cs_z"),
        {"command": "sketch.point", "params": {"point": [CS2_X, -CS_Z]}},
        *constrained_point("p2", "cs2_x", "cs_z"),
        {"command": "sketch.finish", "params": {}},
        {
            "command": "solid.hole",
            "params": {
                "sketch": "CountersunkHolePoints",
                "type": "countersink",
                "diameter": "cs_hole_d",
                "cs_diameter": "cs_d",
                "cs_angle": "cs_angle",
                "depth": "back_wall_thick",
                "direction": [0.0, -1.0, 0.0],
                "targets": ["servo_mount"],
                "name": "BackCountersunkHoles",
            },
        },

        # 11. Counterbored hole from inner shallow pocket face Y=20.4 (+Y)
        {"command": "sketch.create", "params": {"plane": "XZ", "offset": "depth - mid_wall_thick", "name": "CounterboreHolePoint"}},
        {"command": "sketch.point", "params": {"point": [CB_X, -CB_Z]}},
        *constrained_point("p1", "cb_x", "cb_z"),
        {"command": "sketch.finish", "params": {}},
        {
            "command": "solid.hole",
            "params": {
                "sketch": "CounterboreHolePoint",
                "type": "counterbore",
                "diameter": "cb_hole_d",
                "cb_diameter": "cb_d",
                "cb_depth": "cb_depth",
                "depth": "mid_wall_thick",
                "direction": [0.0, 1.0, 0.0],
                "targets": ["servo_mount"],
                "name": "BackCounterboreHole",
            },
        },

        # Fillets at the end of the feature tree
        # 12. Outer top longitudinal R5 fillets
        {
            "command": "solid.fillet",
            "params": {
                "name": "OuterTopFillets",
                "radius": "outer_top_r",
                "body": "servo_mount",
                "edges": [
                    [x_body_min, DEPTH / 2.0, HEIGHT],
                    [x_body_max, DEPTH / 2.0, HEIGHT],
                ],
            },
        },
        # 13. Mounting tab vertical corner fillets (8 outer + 4 inner)
        {
            "command": "solid.fillet",
            "params": {
                "name": "TabVerticalFillets",
                "radius": "fillet_r",
                "body": "servo_mount",
                "edges": [
                    # Front-left tab
                    [0.0, 0.0, TAB_T / 2.0],
                    [0.0, TAB_DEPTH, TAB_T / 2.0],
                    [TAB_LEN, TAB_DEPTH, TAB_T / 2.0],
                    # Back-left tab
                    [0.0, DEPTH - TAB_DEPTH, TAB_T / 2.0],
                    [0.0, DEPTH, TAB_T / 2.0],
                    [TAB_LEN, DEPTH - TAB_DEPTH, TAB_T / 2.0],
                    # Front-right tab
                    [WIDTH, 0.0, TAB_T / 2.0],
                    [WIDTH, TAB_DEPTH, TAB_T / 2.0],
                    [WIDTH - TAB_LEN, TAB_DEPTH, TAB_T / 2.0],
                    # Back-right tab
                    [WIDTH, DEPTH - TAB_DEPTH, TAB_T / 2.0],
                    [WIDTH, DEPTH, TAB_T / 2.0],
                    [WIDTH - TAB_LEN, DEPTH - TAB_DEPTH, TAB_T / 2.0],
                ],
            },
        },
        # 14. Horizontal step fillets where main body walls meet tab tops
        {
            "command": "solid.fillet",
            "params": {
                "name": "TabStepFillets",
                "radius": "fillet_r",
                "body": "servo_mount",
                "edges": [
                    [TAB_LEN, TAB_DEPTH / 2.0, TAB_T],
                    [TAB_LEN, DEPTH - TAB_DEPTH / 2.0, TAB_T],
                    [WIDTH - TAB_LEN, TAB_DEPTH / 2.0, TAB_T],
                    [WIDTH - TAB_LEN, DEPTH - TAB_DEPTH / 2.0, TAB_T],
                ],
            },
        },
        # 15. Floor slot vertical corner fillets
        {
            "command": "solid.fillet",
            "params": {
                "name": "FloorSlotCornerFillets",
                "radius": "fillet_r",
                "body": "servo_mount",
                "edges": [
                    [SLOT_X_MIN, SLOT_Y_MIN, FLOOR_T / 2.0],
                    [SLOT_X_MIN + SLOT_W, SLOT_Y_MIN, FLOOR_T / 2.0],
                    [SLOT_X_MIN + SLOT_W, SLOT_Y_MIN + SLOT_H, FLOOR_T / 2.0],
                    [SLOT_X_MIN, SLOT_Y_MIN + SLOT_H, FLOOR_T / 2.0],
                ],
            },
        },
        # 16. Inner cavity longitudinal corner fillets (R1)
        {
            "command": "solid.fillet",
            "params": {
                "name": "CavityCornerFillets",
                "radius": "fillet_r",
                "body": "servo_mount",
                "edges": [
                    [x_cav_min, 9.0, FLOOR_T],
                    [x_cav_min, 9.0, HEIGHT - ROOF_T],
                    [x_cav_max, 9.0, FLOOR_T],
                    [x_cav_max, 9.0, HEIGHT - ROOF_T],
                ],
            },
        },
    ]
    return cmds


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"commands": commands()}, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(commands())} commands)")


if __name__ == "__main__":
    main()
