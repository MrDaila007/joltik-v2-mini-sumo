#!/usr/bin/env python3
"""Generate the parametric SolidCraft command script for the Joltik V2 charger port."""

from __future__ import annotations

import json
import math
from pathlib import Path

OUT = Path(__file__).with_name("charger_port.json")

# Measured from assembly body Fillet5 (local origin = source bbox min).
OVERALL_WIDTH = 57.0
Y_BACK = 31.044133
BAR_DEPTH = 6.135544
Y_BAR_FRONT = Y_BACK - BAR_DEPTH  # 24.908589
TOTAL_HEIGHT = 9.0
ARM_THICKNESS = 5.0
LOWER_BAR_H = TOTAL_HEIGHT - ARM_THICKNESS  # 4.0
LOWER_BAR_INSET = 1.5
FILLET_R = 1.5

EAR_HOLE_X = 2.0
EAR_HOLE_Y = 3.0
EAR_HOLE_D = 3.0
EAR_OUTER_R = 3.0

ARM_INNER_X = 5.0
WAIST_OUTER_X = 2.0
WAIST_R_CONC = 10.0
INNER_BLEND_R = 2.0
WAIST_Y1 = 11.993888
WAIST_Y2 = 17.527549

H1_X = 7.102865
H2_X = 20.0
H3_X = 37.0
H4_X = 50.998414
BAR_HOLE_Y = 28.544133
H4_Y = 28.527549
BAR_HOLE_D = 3.0
H4_D = 3.033169
BOSS_H = 3.0

CUT1_X1 = 22.0
CUT1_X2 = 35.0
CUT1_Z = 3.0
CUT2_X1 = 38.6
CUT2_X2 = 49.381830
CUT2_Z = 3.5
CUT_CHAMFER = 0.5

HEX_AF = 5.5
HEX_DEPTH = 2.0


def param_cmd(name: str, expr: str, comment: str) -> dict:
    return {
        "command": "parameters.add",
        "params": {"name": name, "expression": expr, "comment": comment},
    }


def upper_profile_points() -> dict[str, tuple[float, float]]:
    """Compute exact 2D points for the symmetric upper U-shaped body."""
    cx_waist_l = WAIST_OUTER_X - WAIST_R_CONC  # -8.0
    dx_w = (WAIST_OUTER_X - FILLET_R) - cx_waist_l  # 9.5... wait: FILLET_R - cx_waist_l = 9.5
    dx_w = FILLET_R - cx_waist_l
    r_sum_w = WAIST_R_CONC + FILLET_R  # 11.5
    dy_w = math.sqrt(r_sum_w**2 - dx_w**2)  # sqrt(42) = 6.480741
    t_w = WAIST_R_CONC / r_sum_w
    tx_w = cx_waist_l + t_w * dx_w  # 0.260870
    ty_w1 = WAIST_Y1 - t_w * dy_w  # 6.358461
    ty_w2 = WAIST_Y2 + t_w * dy_w  # 23.162976
    y_f128 = WAIST_Y1 - dy_w  # 5.513147
    y_f127 = WAIST_Y2 + dy_w  # 24.008290

    r_inner = WAIST_R_CONC + (ARM_INNER_X - WAIST_OUTER_X)  # 13.0
    cy_blend = Y_BAR_FRONT - INNER_BLEND_R  # 22.908589
    dy_b = cy_blend - WAIST_Y2  # 5.381040
    r_sum_b = r_inner + INNER_BLEND_R  # 15.0
    dx_b = math.sqrt(r_sum_b**2 - dy_b**2)  # 14.001586
    cx_blend = cx_waist_l + dx_b  # 6.001586
    t_b = r_inner / r_sum_b
    tx_b = cx_waist_l + t_b * dx_b  # 4.134708
    ty_b = WAIST_Y2 + t_b * dy_b  # 22.191117

    return {
        "cx_waist_l": (cx_waist_l, 0.0),
        "tx_w": (tx_w, 0.0),
        "ty_w1": (0.0, ty_w1),
        "ty_w2": (0.0, ty_w2),
        "y_f128": (0.0, y_f128),
        "y_f127": (0.0, y_f127),
        "r_inner": (r_inner, 0.0),
        "cx_blend": (cx_blend, cy_blend),
        "tx_b": (tx_b, ty_b),
    }


def add_arc_expr(
    cmds: list[dict],
    center: list[str | float],
    start: list[str | float],
    end: list[str | float],
    clockwise: bool = False,
) -> None:
    cmds.append({
        "command": "sketch.arc.center_point",
        "params": {
            "center": center,
            "start": start,
            "end": end,
            "clockwise": clockwise,
        },
    })


def add_line_expr(
    cmds: list[dict],
    start: list[str | float],
    end: list[str | float],
) -> None:
    cmds.append({
        "command": "sketch.line",
        "params": {"points": [start, end]},
    })


def build_commands() -> list[dict]:
    cmds: list[dict] = [
        # --- Primary parameters ---
        param_cmd("overall_width", f"{OVERALL_WIDTH} mm", "Overall X span of the charger port bracket"),
        param_cmd("y_back", f"{Y_BACK} mm", "Back face Y coordinate of the rear bar"),
        param_cmd("bar_depth", f"{BAR_DEPTH} mm", "Front-to-back depth of the rear bar"),
        param_cmd("total_height", f"{TOTAL_HEIGHT} mm", "Overall Z height of the part"),
        param_cmd("arm_thickness", f"{ARM_THICKNESS} mm", "Z thickness of the side arms and upper bar"),
        param_cmd("lower_bar_inset", f"{LOWER_BAR_INSET} mm", "X inset of lower rear bar from each side"),
        param_cmd("fillet_r", f"{FILLET_R} mm", "Main blend fillet radius (Fillet5)"),
        # Ear and arm profile
        param_cmd("ear_hole_x", f"{EAR_HOLE_X} mm", "Left ear hole X offset from left side"),
        param_cmd("ear_hole_y", f"{EAR_HOLE_Y} mm", "Ear hole Y coordinate from front edge"),
        param_cmd("ear_hole_d", f"{EAR_HOLE_D} mm", "Ear mounting hole diameter"),
        param_cmd("ear_outer_r", f"{EAR_OUTER_R} mm", "Ear inner-side outer arc radius"),
        param_cmd("arm_inner_x", f"{ARM_INNER_X} mm", "Left arm straight inner wall X"),
        param_cmd("waist_outer_x", f"{WAIST_OUTER_X} mm", "Left arm waist outer straight wall X"),
        param_cmd("waist_r_conc", f"{WAIST_R_CONC} mm", "Arm outer concave waist arc radius"),
        param_cmd("inner_blend_r", f"{INNER_BLEND_R} mm", "Inner corner blend radius to rear bar"),
        param_cmd("waist_y1", f"{WAIST_Y1} mm", "Lower waist arc center Y"),
        param_cmd("waist_y2", f"{WAIST_Y2} mm", "Upper waist arc center Y"),
        # Rear bar holes and bosses
        param_cmd("h1_x", f"{H1_X} mm", "Rear bar hole 1 X coordinate"),
        param_cmd("h2_x", f"{H2_X} mm", "Rear bar hole 2 X coordinate"),
        param_cmd("h3_x", f"{H3_X} mm", "Rear bar hole 3 X coordinate"),
        param_cmd("h4_x", f"{H4_X} mm", "Rear bar hole 4 X coordinate"),
        param_cmd("bar_hole_y", f"{BAR_HOLE_Y} mm", "Rear bar holes 1-3 Y coordinate"),
        param_cmd("h4_y", f"{H4_Y} mm", "Rear bar hole 4 Y coordinate (shifted in source)"),
        param_cmd("bar_hole_d", f"{BAR_HOLE_D} mm", "Rear bar holes 1-3 diameter"),
        param_cmd("h4_d", f"{H4_D} mm", "Rear bar hole 4 diameter (oversize in source)"),
        param_cmd("boss_h", f"{BOSS_H} mm", "Nominal height of rear hex-nut bosses before fillet"),
        # Top cutouts
        param_cmd("cut1_x1", f"{CUT1_X1} mm", "Cutout 1 left wall X"),
        param_cmd("cut1_x2", f"{CUT1_X2} mm", "Cutout 1 right wall X"),
        param_cmd("cut1_z", f"{CUT1_Z} mm", "Cutout 1 floor Z"),
        param_cmd("cut2_x1", f"{CUT2_X1} mm", "Cutout 2 left wall X"),
        param_cmd("cut2_x2", f"{CUT2_X2} mm", "Cutout 2 right wall X"),
        param_cmd("cut2_z", f"{CUT2_Z} mm", "Cutout 2 floor Z"),
        param_cmd("cut_chamfer", f"{CUT_CHAMFER} mm", "Bottom inner 45 deg chamfer on cutouts"),
        # Hex nut pockets
        param_cmd("hex_af", f"{HEX_AF} mm", "M3 hex nut pocket flat-to-flat distance"),
        param_cmd("hex_depth", f"{HEX_DEPTH} mm", "Hex nut pocket depth from bottom face"),
        # --- Derived parameters ---
        param_cmd("lower_bar_height", "total_height - arm_thickness", "Height of lower rear bar"),
        param_cmd("y_bar_front", "y_back - bar_depth", "Front face Y of the rear bar"),
        param_cmd("ear_r_x", "overall_width - ear_hole_x", "Right ear hole X"),
        param_cmd("boss_r", "bar_hole_y - y_bar_front", "Outer radius of bosses 1-3 (tangent to bar front)"),
        param_cmd("boss4_r", "h4_y - y_bar_front", "Outer radius of boss 4 (tangent to bar front)"),
        # Derived tangent geometry for upper body
        param_cmd("cx_waist_l", "waist_outer_x - waist_r_conc", "Left waist arc center X"),
        param_cmd("waist_dy", "sqrt((waist_r_conc + fillet_r)^2 - (fillet_r - cx_waist_l)^2)", "Y delta between waist and fillet centers"),
        param_cmd("tx_w_l", "cx_waist_l + waist_r_conc / (waist_r_conc + fillet_r) * (fillet_r - cx_waist_l)", "Left waist tangent point X"),
        param_cmd("ty_w1", "waist_y1 - waist_r_conc / (waist_r_conc + fillet_r) * waist_dy", "Lower waist tangent point Y"),
        param_cmd("ty_w2", "waist_y2 + waist_r_conc / (waist_r_conc + fillet_r) * waist_dy", "Upper waist tangent point Y"),
        param_cmd("y_f128", "waist_y1 - waist_dy", "Lower waist R1.5 center Y"),
        param_cmd("y_f127", "waist_y2 + waist_dy", "Upper waist R1.5 center Y"),
        param_cmd("r_inner_curve", "waist_r_conc + arm_inner_x - waist_outer_x", "Inner rear arc radius (concentric with waist)"),
        param_cmd("cy_blend", "y_bar_front - inner_blend_r", "Inner R2 blend center Y"),
        param_cmd("blend_dx", "sqrt((r_inner_curve + inner_blend_r)^2 - (cy_blend - waist_y2)^2)", "X delta to inner blend center"),
        param_cmd("cx_blend_l", "cx_waist_l + blend_dx", "Left inner blend center X"),
        param_cmd("tx_b_l", "cx_waist_l + r_inner_curve / (r_inner_curve + inner_blend_r) * blend_dx", "Left inner blend tangent X"),
        param_cmd("ty_b", "waist_y2 + r_inner_curve / (r_inner_curve + inner_blend_r) * (cy_blend - waist_y2)", "Inner blend tangent Y"),
        # Derived fillet intersection X offsets on rear wall (boss outer fillet R=fillet_r)
        param_cmd("boss_fillet_dx", "sqrt((boss_r + fillet_r)^2 - (bar_hole_y - y_back - fillet_r)^2)", "X offset from hole 1-3 center to rear fillet tangent"),
        param_cmd("boss4_fillet_dx", "sqrt((boss4_r + fillet_r)^2 - (h4_y - y_back - fillet_r)^2)", "X offset from hole 4 center to rear fillet tangent"),
    ]

    # --- Sketch 1: Upper U-shaped body (XY at Z = lower_bar_height) ---
    # Traverse CCW around outer profile using exact parametric expression coordinates.
    # Expression coordinates automatically pin each point to parameters (dof = 0).
    W = "overall_width"
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": "lower_bar_height", "name": "upper_body_sketch"}})

    # Left outer lower corner: (fillet_r, 0) -> (0, fillet_r) [CW]
    add_line_expr(cmds, ["fillet_r", 0], ["ear_hole_x", 0])
    # Ear inner arc (CCW around (ear_hole_x, ear_hole_y)) from (ear_hole_x, 0) to (arm_inner_x, ear_hole_y)
    add_arc_expr(cmds, ["ear_hole_x", "ear_hole_y"], ["ear_hole_x", 0], ["arm_inner_x", "ear_hole_y"], clockwise=False)
    # Left inner arm straight wall
    add_line_expr(cmds, ["arm_inner_x", "ear_hole_y"], ["arm_inner_x", "waist_y2"])
    # Left inner rear R13 arc (CCW around (cx_waist_l, waist_y2))
    add_arc_expr(cmds, ["cx_waist_l", "waist_y2"], ["arm_inner_x", "waist_y2"], ["tx_b_l", "ty_b"], clockwise=False)
    # Left inner R2 blend arc (CW around (cx_blend_l, cy_blend))
    add_arc_expr(cmds, ["cx_blend_l", "cy_blend"], ["tx_b_l", "ty_b"], ["cx_blend_l", "y_bar_front"], clockwise=True)
    # Rear bar front edge
    add_line_expr(cmds, ["cx_blend_l", "y_bar_front"], [f"{W} - cx_blend_l", "y_bar_front"])
    # Right inner R2 blend arc (CW around (W - cx_blend_l, cy_blend))
    add_arc_expr(cmds, [f"{W} - cx_blend_l", "cy_blend"], [f"{W} - cx_blend_l", "y_bar_front"], [f"{W} - tx_b_l", "ty_b"], clockwise=True)
    # Right inner rear R13 arc (CCW around (W - cx_waist_l, waist_y2))
    add_arc_expr(cmds, [f"{W} - cx_waist_l", "waist_y2"], [f"{W} - tx_b_l", "ty_b"], [f"{W} - arm_inner_x", "waist_y2"], clockwise=False)
    # Right inner arm straight wall
    add_line_expr(cmds, [f"{W} - arm_inner_x", "waist_y2"], [f"{W} - arm_inner_x", "ear_hole_y"])
    # Right ear inner arc (CCW around (ear_r_x, ear_hole_y))
    add_arc_expr(cmds, ["ear_r_x", "ear_hole_y"], [f"{W} - arm_inner_x", "ear_hole_y"], ["ear_r_x", 0], clockwise=False)
    # Right ear front flat
    add_line_expr(cmds, ["ear_r_x", 0], [f"{W} - fillet_r", 0])
    # Right outer front corner R1.5 (CCW around (W - fillet_r, fillet_r))
    add_arc_expr(cmds, [f"{W} - fillet_r", "fillet_r"], [f"{W} - fillet_r", 0], [W, "fillet_r"], clockwise=False)
    # Right outer lower straight wall
    add_line_expr(cmds, [W, "fillet_r"], [W, "y_f128"])
    # Right lower waist R1.5 (CCW around (W - fillet_r, y_f128))
    add_arc_expr(cmds, [f"{W} - fillet_r", "y_f128"], [W, "y_f128"], [f"{W} - tx_w_l", "ty_w1"], clockwise=False)
    # Right lower concave waist R10 (CW around (W - cx_waist_l, waist_y1))
    add_arc_expr(cmds, [f"{W} - cx_waist_l", "waist_y1"], [f"{W} - tx_w_l", "ty_w1"], [f"{W} - waist_outer_x", "waist_y1"], clockwise=True)
    # Right waist straight outer wall
    add_line_expr(cmds, [f"{W} - waist_outer_x", "waist_y1"], [f"{W} - waist_outer_x", "waist_y2"])
    # Right upper concave waist R10 (CW around (W - cx_waist_l, waist_y2))
    add_arc_expr(cmds, [f"{W} - cx_waist_l", "waist_y2"], [f"{W} - waist_outer_x", "waist_y2"], [f"{W} - tx_w_l", "ty_w2"], clockwise=True)
    # Right upper waist R1.5 (CCW around (W - fillet_r, y_f127))
    add_arc_expr(cmds, [f"{W} - fillet_r", "y_f127"], [f"{W} - tx_w_l", "ty_w2"], [W, "y_f127"], clockwise=False)
    # Right outer upper straight wall
    add_line_expr(cmds, [W, "y_f127"], [W, "y_back - fillet_r"])
    # Right rear corner R1.5 (CCW around (W - fillet_r, y_back - fillet_r))
    add_arc_expr(cmds, [f"{W} - fillet_r", "y_back - fillet_r"], [W, "y_back - fillet_r"], [f"{W} - fillet_r", "y_back"], clockwise=False)
    # Back face
    add_line_expr(cmds, [f"{W} - fillet_r", "y_back"], ["fillet_r", "y_back"])
    # Left rear corner R1.5 (CCW around (fillet_r, y_back - fillet_r))
    add_arc_expr(cmds, ["fillet_r", "y_back - fillet_r"], ["fillet_r", "y_back"], [0, "y_back - fillet_r"], clockwise=False)
    # Left outer upper straight wall
    add_line_expr(cmds, [0, "y_back - fillet_r"], [0, "y_f127"])
    # Left upper waist R1.5 (CCW around (fillet_r, y_f127))
    add_arc_expr(cmds, ["fillet_r", "y_f127"], [0, "y_f127"], ["tx_w_l", "ty_w2"], clockwise=False)
    # Left upper concave waist R10 (CW around (cx_waist_l, waist_y2))
    add_arc_expr(cmds, ["cx_waist_l", "waist_y2"], ["tx_w_l", "ty_w2"], ["waist_outer_x", "waist_y2"], clockwise=True)
    # Left waist straight outer wall
    add_line_expr(cmds, ["waist_outer_x", "waist_y2"], ["waist_outer_x", "waist_y1"])
    # Left lower concave waist R10 (CW around (cx_waist_l, waist_y1))
    add_arc_expr(cmds, ["cx_waist_l", "waist_y1"], ["waist_outer_x", "waist_y1"], ["tx_w_l", "ty_w1"], clockwise=True)
    # Left lower waist R1.5 (CCW around (fillet_r, y_f128))
    add_arc_expr(cmds, ["fillet_r", "y_f128"], ["tx_w_l", "ty_w1"], [0, "y_f128"], clockwise=False)
    # Left outer lower straight wall
    add_line_expr(cmds, [0, "y_f128"], [0, "fillet_r"])
    # Left outer front corner R1.5 (CCW around (fillet_r, fillet_r))
    add_arc_expr(cmds, ["fillet_r", "fillet_r"], [0, "fillet_r"], ["fillet_r", 0], clockwise=False)

    cmds.append({"command": "sketch.solve", "params": {}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({
        "command": "solid.extrude",
        "params": {
            "sketch": "upper_body_sketch",
            "distance": "arm_thickness",
            "operation": "new",
            "body_name": "charger_port",
            "name": "upper_body",
        },
    })

    # --- Sketch 2: Lower rear bar (XY at Z = 0, extruded to lower_bar_height) ---
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": 0, "name": "lower_bar_sketch"}})
    add_line_expr(cmds, ["lower_bar_inset", "y_bar_front"], [f"{W} - lower_bar_inset", "y_bar_front"])
    add_line_expr(cmds, [f"{W} - lower_bar_inset", "y_bar_front"], [f"{W} - lower_bar_inset", "y_back"])
    add_line_expr(cmds, [f"{W} - lower_bar_inset", "y_back"], ["lower_bar_inset", "y_back"])
    add_line_expr(cmds, ["lower_bar_inset", "y_back"], ["lower_bar_inset", "y_bar_front"])
    cmds.append({"command": "sketch.solve", "params": {}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({
        "command": "solid.extrude",
        "params": {
            "sketch": "lower_bar_sketch",
            "distance": "lower_bar_height",
            "operation": "join",
            "name": "lower_rear_bar",
        },
    })

    # --- Sketch 3: Four rear cylindrical bosses with vertical R1.5 concave fillets ---
    # Extruded from Z = 0 to Z = boss_h + fillet_r (4.5 mm), then trimmed at the top by the
    # horizontal YZ-plane R1.5 fillet cut to reproduce the exact source rolling-ball blend.
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": 0, "name": "bosses_sketch"}})
    boss_specs = [
        ("h1_x", "bar_hole_y", "boss_r", "boss_fillet_dx"),
        ("h2_x", "bar_hole_y", "boss_r", "boss_fillet_dx"),
        ("h3_x", "bar_hole_y", "boss_r", "boss_fillet_dx"),
        ("h4_x", "h4_y", "boss4_r", "boss4_fillet_dx"),
    ]
    for hx, hy, br, dx in boss_specs:
        # Tangent point between left fillet circle (hx - dx, y_back + fillet_r) and boss circle (hx, hy)
        tx_l = f"{hx} - {br} / ({br} + fillet_r) * {dx}"
        tx_r = f"{hx} + {br} / ({br} + fillet_r) * {dx}"
        ty = f"{hy} + {br} / ({br} + fillet_r) * (y_back + fillet_r - {hy})"
        # Closed profile: straight back edge along y_back, left R1.5 concave, boss outer arc, right R1.5 concave
        add_line_expr(cmds, [f"{hx} + {dx}", "y_back"], [f"{hx} - {dx}", "y_back"])
        add_arc_expr(cmds, [f"{hx} - {dx}", "y_back + fillet_r"], [f"{hx} - {dx}", "y_back"], [tx_l, ty], clockwise=False)
        add_arc_expr(cmds, [hx, hy], [tx_l, ty], [tx_r, ty], clockwise=True)
        add_arc_expr(cmds, [f"{hx} + {dx}", "y_back + fillet_r"], [tx_r, ty], [f"{hx} + {dx}", "y_back"], clockwise=False)
    cmds.append({"command": "sketch.solve", "params": {}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({
        "command": "solid.extrude",
        "params": {
            "sketch": "bosses_sketch",
            "distance": "boss_h + fillet_r",
            "operation": "join",
            "name": "rear_bosses",
        },
    })

    # --- Sketch 4: Horizontal concave R1.5 fillet cut above bosses (YZ plane) ---
    # YZ plane maps sketch (u, v) -> world (0, u, v), normal +X.
    cmds.append({"command": "sketch.create", "params": {"plane": "YZ", "offset": 0, "name": "boss_top_fillet_sketch"}})
    # Remove everything in the box u=[y_back, y_back + boss_r], v=[boss_h, boss_h + fillet_r] outside the R1.5 arc
    # centered at (u = y_back + fillet_r, v = boss_h + fillet_r).
    add_line_expr(cmds, ["y_back", "boss_h + fillet_r"], ["y_back + boss_r", "boss_h + fillet_r"])
    add_line_expr(cmds, ["y_back + boss_r", "boss_h + fillet_r"], ["y_back + boss_r", "boss_h"])
    add_line_expr(cmds, ["y_back + boss_r", "boss_h"], ["y_back + fillet_r", "boss_h"])
    add_arc_expr(
        cmds,
        ["y_back + fillet_r", "boss_h + fillet_r"],
        ["y_back + fillet_r", "boss_h"],
        ["y_back", "boss_h + fillet_r"],
        clockwise=True,
    )
    cmds.append({"command": "sketch.solve", "params": {}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({
        "command": "solid.extrude",
        "params": {
            "sketch": "boss_top_fillet_sketch",
            "distance": "overall_width",
            "operation": "cut",
            "name": "boss_top_fillet_cut",
        },
    })

    # --- Fillets on lower rear bar ends and bottom perimeter (R = 1.5 mm) ---
    cmds.append({
        "command": "solid.fillet",
        "params": {
            "edges": [
                [LOWER_BAR_INSET, (Y_BAR_FRONT + Y_BACK) / 2.0, LOWER_BAR_H],
                [OVERALL_WIDTH - LOWER_BAR_INSET, (Y_BAR_FRONT + Y_BACK) / 2.0, LOWER_BAR_H],
            ],
            "radius": "fillet_r",
            "tangent_chain": False,
            "body": "charger_port",
            "name": "under_arm_fillets",
        },
    })
    cmds.append({
        "command": "solid.fillet",
        "params": {
            "edges": [
                [OVERALL_WIDTH / 2.0, Y_BACK, 0.0],
            ],
            "radius": "fillet_r",
            "tangent_chain": True,
            "body": "charger_port",
            "name": "bottom_back_fillet",
        },
    })
    # Cut the two straight bottom side R1.5 corner fillets along Y (matches source f114/f97)
    # without conflicting with the back boss tangent-chain fillet ends.
    cmds.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": "y_bar_front", "name": "bot_side_fillets_sketch"}})
    add_line_expr(cmds, ["lower_bar_inset", 0], ["lower_bar_inset + fillet_r", 0])
    add_arc_expr(
        cmds,
        ["lower_bar_inset + fillet_r", "-fillet_r"],
        ["lower_bar_inset + fillet_r", 0],
        ["lower_bar_inset", "-fillet_r"],
        clockwise=False,
    )
    add_line_expr(cmds, ["lower_bar_inset", "-fillet_r"], ["lower_bar_inset", 0])
    add_line_expr(cmds, [f"{W} - lower_bar_inset - fillet_r", 0], [f"{W} - lower_bar_inset", 0])
    add_line_expr(cmds, [f"{W} - lower_bar_inset", 0], [f"{W} - lower_bar_inset", "-fillet_r"])
    add_arc_expr(
        cmds,
        [f"{W} - lower_bar_inset - fillet_r", "-fillet_r"],
        [f"{W} - lower_bar_inset", "-fillet_r"],
        [f"{W} - lower_bar_inset - fillet_r", 0],
        clockwise=False,
    )
    cmds.append({"command": "sketch.solve", "params": {}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({
        "command": "solid.extrude",
        "params": {
            "sketch": "bot_side_fillets_sketch",
            "distance": "bar_depth",
            "operation": "cut",
            "name": "bottom_side_fillets",
        },
    })

    # --- Sketch 5: Top cutouts (XZ plane at y = y_bar_front, extruded +Y through rear bar) ---
    # XZ plane maps sketch (u, v) -> world (u, offset, -v), normal +Y.
    cmds.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": "y_bar_front", "name": "cutouts_sketch"}})
    for x1, x2, z_floor in [("cut1_x1", "cut1_x2", "cut1_z"), ("cut2_x1", "cut2_x2", "cut2_z")]:
        # Sketch v = -z; cut from z_floor to total_height + 0.5 with 0.5 mm 45 deg bottom chamfers
        add_line_expr(cmds, [x1, "-(total_height + 0.5)"], [x2, "-(total_height + 0.5)"])
        add_line_expr(cmds, [x2, "-(total_height + 0.5)"], [x2, f"-({z_floor} + cut_chamfer)"])
        add_line_expr(cmds, [x2, f"-({z_floor} + cut_chamfer)"], [f"{x2} - cut_chamfer", f"-{z_floor}"])
        add_line_expr(cmds, [f"{x2} - cut_chamfer", f"-{z_floor}"], [f"{x1} + cut_chamfer", f"-{z_floor}"])
        add_line_expr(cmds, [f"{x1} + cut_chamfer", f"-{z_floor}"], [x1, f"-({z_floor} + cut_chamfer)"])
        add_line_expr(cmds, [x1, f"-({z_floor} + cut_chamfer)"], [x1, "-(total_height + 0.5)"])
    cmds.append({"command": "sketch.solve", "params": {}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({
        "command": "solid.extrude",
        "params": {
            "sketch": "cutouts_sketch",
            "distance": "bar_depth + boss_r + 1",
            "operation": "cut",
            "name": "top_cutouts",
        },
    })

    # --- Sketch 6: 6 through holes (XY at Z = total_height, cut through all -Z) ---
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": "total_height", "name": "holes_sketch"}})
    hole_specs = [
        ("ear_hole_x", "ear_hole_y", "ear_hole_d"),
        ("h1_x", "bar_hole_y", "bar_hole_d"),
        ("h2_x", "bar_hole_y", "bar_hole_d"),
        ("h3_x", "bar_hole_y", "bar_hole_d"),
        ("h4_x", "h4_y", "h4_d"),
        ("ear_r_x", "ear_hole_y", "ear_hole_d"),
    ]
    for hx, hy, hd in hole_specs:
        cmds.append({
            "command": "sketch.circle.center",
            "params": {"center": [hx, hy], "radius": f"({hd}) / 2"},
        })
    cmds.append({"command": "sketch.solve", "params": {}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({
        "command": "solid.extrude",
        "params": {
            "sketch": "holes_sketch",
            "distance": "total_height",
            "direction": "negative",
            "operation": "cut",
            "name": "mounting_holes",
        },
    })

    # --- Sketch 7: 4 hex nut pockets (XY at Z = 0, cut +Z by hex_depth) ---
    # Flats parallel to X (vertices at 0, 60, 120, 180, 240, 300 deg); exact parametric coords => dof 0.
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": 0, "name": "hex_pockets_sketch"}})
    r_hex = "hex_af / sqrt(3)"
    half_r = "hex_af / (2 * sqrt(3))"
    half_af = "hex_af / 2"
    for hx, hy in [("h1_x", "bar_hole_y"), ("h2_x", "bar_hole_y"), ("h3_x", "bar_hole_y"), ("h4_x", "h4_y")]:
        pts = [
            [f"{hx} + {r_hex}", hy],
            [f"{hx} + {half_r}", f"{hy} + {half_af}"],
            [f"{hx} - {half_r}", f"{hy} + {half_af}"],
            [f"{hx} - {r_hex}", hy],
            [f"{hx} - {half_r}", f"{hy} - {half_af}"],
            [f"{hx} + {half_r}", f"{hy} - {half_af}"],
        ]
        for i in range(6):
            add_line_expr(cmds, pts[i], pts[(i + 1) % 6])
    cmds.append({"command": "sketch.solve", "params": {}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({
        "command": "solid.extrude",
        "params": {
            "sketch": "hex_pockets_sketch",
            "distance": "hex_depth",
            "operation": "cut",
            "name": "hex_nut_pockets",
        },
    })

    return cmds


def main() -> None:
    OUT.write_text(json.dumps({"commands": build_commands()}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
