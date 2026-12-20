#!/usr/bin/env python3
"""Emit a 100% native SolidCraft script for Main_1 (Cut-Extrude10).

No imported STEP base feature is used. Output is JSON suitable for
`solidcraft-cli run - --save main_chassis.sc`.
"""

import json
import math

WIDTH = 96.0
DEPTH = 55.4285320975
TOP = 23.9928187273
FLOOR = 1.8788187273
RAIL_TOP = TOP - 4.0
RAIL_W = 8.0
FLOOR_FILLET = 0.55
SHOULDER_Z = TOP - 22.45  # 1.5428187273
RAMP_TOP_Y = TOP / math.sqrt(3.0)  # 13.8522616471
BACK_LAND_Y = RAMP_TOP_Y + 5.0  # 18.8522616471
STEP_Y = 43.3865997586
TARGET = "main_chassis"

# Side window as measured on the left outer rail face (exact source contour).
WINDOW = [
    ((26.0867986706, 1.9928187273),),
    ((42.2704948609, 1.9928187273),),
    ((43.1658436719, 2.3976966143), (43.4585320975, 3.3357313101)),
    ((43.4585320975, 13.3610415616),),
    ((43.1671461052, 14.3008596648), (42.2708419665, 14.7068187273)),
    ((26.0871457762, 14.7068187273),),
    ((25.2430450824, 14.3529433543), (24.8939893453, 13.5068382418)),
    ((24.8961269372, 13.4352445878), (24.9025320975, 13.3639059972)),
    ((24.9025320975, 3.3385957457),),
    ((24.8958667661, 3.265832867), (24.8936422397, 3.1927992128)),
    ((25.2426979734, 2.3466941038), (26.0867986706, 1.9928187273)),
]


def rounded_rect_pts(x0, y0, x1, y1, r):
    """CCW closed loop with 4 quarter-circle corners of radius r."""
    s = r / math.sqrt(2.0)
    k = r - s
    return [
        ((x0 + r, y0),),
        ((x1 - r, y0),),
        ((x1 - k, y0 + k), (x1, y0 + r)),
        ((x1, y1 - r),),
        ((x1 - k, y1 - k), (x1 - r, y1)),
        ((x0 + r, y1),),
        ((x0 + k, y1 - k), (x0, y1 - r)),
        ((x0, y0 + r),),
        ((x0 + k, y0 + k), (x0 + r, y0)),
    ]


def build():
    commands = []

    def add(command, **params):
        commands.append({"command": command, "params": params})

    def profile(name, origin, x_dir, y_dir, points, fix=True):
        add("sketch.create", name=name, plane=dict(origin=origin, x_dir=x_dir, y_dir=y_dir))
        assert abs(points[0][0][0] - points[-1][-1][0]) < 1e-6 and abs(points[0][0][1] - points[-1][-1][1]) < 1e-6, name
        start = points[0][0]
        lines, arcs = 0, 0
        for segment in points[1:]:
            end = segment[-1]
            if len(segment) == 1:
                lines += 1
                add("sketch.line", points=[start, end])
                entity = f"l{lines}"
            else:
                arcs += 1
                add("sketch.arc.three_point", start=start, through=segment[0], end=end)
                entity = f"a{arcs}"
            if fix:
                add("sketch.constraint.fix", entity=entity)
            start = end
        add("sketch.finish")

    def cut_box(name, corner, lengths):
        add("solid.box", name=name, corner=corner, length=lengths[0], width=lengths[1],
            height=lengths[2], operation="cut", targets=[TARGET])

    def drill(name, base, diameter, height, axis="Z"):
        add("solid.cylinder", name=name, base=base, diameter=diameter, height=height,
            axis=axis, operation="cut", targets=[TARGET])

    # ---- Parameters ----
    for name, value, comment in [
        ("chassis_width", WIDTH, "Overall left-to-right width"),
        ("chassis_depth", DEPTH, "Overall front-to-rear depth"),
        ("chassis_height", TOP, "Overall height"),
        ("floor_thickness", FLOOR, "Nominal bottom floor thickness"),
        ("rear_floor_hole_d", 2.5, "Rear floor mounting holes"),
        ("front_floor_hole_d", 2.5, "Front floor mounting holes"),
        ("ledge_hole_d", 3.0, "Rail ledge mounting holes"),
        ("post_hole_d", 3.0, "Corner post mounting holes"),
        ("pin_hole_d", 2.0, "Front side-pocket vertical pin holes"),
        ("front_angled_hole_d", 3.0, "Front 60-degree ramp mounting holes"),
        ("rail_cross_hole_d", 3.0, "Side-wall transverse holes"),
    ]:
        add("parameters.add", name=name, expression=f"{value} mm", comment=comment)

    # ---- 1. Main chassis side profile (solid wedge + rails + top step with concave R1 fillet) ----
    round_y = STEP_Y - 1.0
    # Center of R1 concave fillet at bottom of rear step is (round_y, RAIL_TOP + 1)
    # Wait: arc from (STEP_Y, RAIL_TOP + 1) -> (round_y, RAIL_TOP) curving DOWN/RIGHT through:
    #   (round_y + sin(45), RAIL_TOP + 1 - cos(45)) = (round_y + sqrt(0.5), RAIL_TOP + 1 - sqrt(0.5))
    r1_s = math.sqrt(0.5)
    profile("chassis_side_profile", [0, 0, 0], [0, 1, 0], [0, 0, 1], [
        ((0, 0),),
        ((DEPTH, 0),),
        ((DEPTH, TOP),),
        ((STEP_Y, TOP),),
        ((STEP_Y, RAIL_TOP + 1.0),),
        ((round_y + r1_s, RAIL_TOP + 1.0 - r1_s), (round_y, RAIL_TOP)),
        ((BACK_LAND_Y, RAIL_TOP),),
        ((BACK_LAND_Y, TOP),),
        ((RAMP_TOP_Y, TOP),),
        ((0, 0),),
    ])
    add("solid.extrude", name="chassis_blank", sketch="chassis_side_profile",
        distance="chassis_width", body_name=TARGET)

    # ---- 2. Main interior cavity (rails X=0..8, 88..96; floor Z=FLOOR; R0.55 inner step) ----
    arc = FLOOR_FILLET / math.sqrt(2.0)
    profile("interior_cavity_section", [0, BACK_LAND_Y, 0], [1, 0, 0], [0, 0, 1], [
        ((RAIL_W, TOP + 1.0),),
        ((WIDTH - RAIL_W, TOP + 1.0),),
        ((WIDTH - RAIL_W, SHOULDER_Z),),
        ((WIDTH - RAIL_W - FLOOR_FILLET + arc, SHOULDER_Z - arc), (WIDTH - RAIL_W - FLOOR_FILLET, SHOULDER_Z - FLOOR_FILLET)),
        ((WIDTH - RAIL_W - FLOOR_FILLET, FLOOR),),
        ((RAIL_W + FLOOR_FILLET, FLOOR),),
        ((RAIL_W + FLOOR_FILLET, SHOULDER_Z - FLOOR_FILLET),),
        ((RAIL_W + FLOOR_FILLET - arc, SHOULDER_Z - arc), (RAIL_W, SHOULDER_Z)),
        ((RAIL_W, TOP + 1.0),),
    ])
    add("solid.extrude", name="interior_cavity", sketch="interior_cavity_section",
        distance=f"chassis_depth - {BACK_LAND_Y} + 2 mm", direction="negative",
        operation="cut", targets=[TARGET])

    # ---- 3. Left & right side sensor chambers (Y = 15.5732..BACK_LAND_Y, Z = FLOOR..16.9928) ----
    # Inner angled wall is f193 (u = 9.71394, exactly 2.0 mm outside Cut A's u = 11.71394).
    c30 = math.sqrt(3.0) / 2.0
    for label, side in [("left", 1), ("right", -1)]:
        def mx_c(xv):
            return xv if side == 1 else WIDTH - xv
        x_in_f = (9.71394 + 0.5 * 15.5732) / c30  # 20.2079
        x_in_b = (9.71394 + 0.5 * BACK_LAND_Y) / c30  # 22.1010
        x_out = RAIL_W
        # Cut upper angled chamber (Z = SHOULDER_Z..16.9928) + lower stepped floor (Z = FLOOR..SHOULDER_Z)
        poly_hi = [(mx_c(x_out), 15.5732), (mx_c(x_in_f), 15.5732), (mx_c(x_in_b), BACK_LAND_Y + 0.05), (mx_c(x_out), BACK_LAND_Y + 0.05)]
        if side == -1:
            poly_hi = list(reversed(poly_hi))
        profile(f"{label}_side_chamber_hi_sec", [0, 0, FLOOR], [1, 0, 0], [0, 1, 0],
                [((x, y),) for (x, y) in poly_hi] + [((poly_hi[0][0], poly_hi[0][1]),)])
        add("solid.extrude", name=f"{label}_side_chamber_hi", sketch=f"{label}_side_chamber_hi_sec",
            distance=RAIL_TOP - 3.0 - FLOOR, operation="cut", targets=[TARGET])
        # Restore the exact R0.55 inner rail channel (X=8.0..8.55, Z=0.993..1.879) from Y=15.5732..BACK_LAND_Y
        if side == 1:
            pts_ch = [
                ((RAIL_W, FLOOR),),
                ((RAIL_W + FLOOR_FILLET, FLOOR),),
                ((RAIL_W + FLOOR_FILLET, SHOULDER_Z - FLOOR_FILLET),),
                ((RAIL_W + FLOOR_FILLET - arc, SHOULDER_Z - arc), (RAIL_W, SHOULDER_Z)),
                ((RAIL_W, FLOOR),),
            ]
        else:
            pts_ch = [
                ((WIDTH - RAIL_W, SHOULDER_Z),),
                ((WIDTH - RAIL_W - FLOOR_FILLET + arc, SHOULDER_Z - arc), (WIDTH - RAIL_W - FLOOR_FILLET, SHOULDER_Z - FLOOR_FILLET)),
                ((WIDTH - RAIL_W - FLOOR_FILLET, FLOOR),),
                ((WIDTH - RAIL_W, FLOOR),),
                ((WIDTH - RAIL_W, SHOULDER_Z),),
            ]
        profile(f"{label}_side_chamber_ch_sec", [0, 15.5732, 0], [1, 0, 0], [0, 0, 1], pts_ch)
        add("solid.extrude", name=f"{label}_side_chamber_ch", sketch=f"{label}_side_chamber_ch_sec",
            distance=BACK_LAND_Y - 15.5732 + 0.05, direction="negative",
            operation="cut", targets=[TARGET])

    # Center bulkhead recess: rear wall f9 sits at Y = 18.39487 (0.4574 mm forward of BACK_LAND_Y), Z = FLOOR..16.9928
    # Bounded in X by f13 (left 15 deg: 0.965926*x + 0.258819*y = 45.16694) and mirrored f8 (right 15 deg).
    # Note: f13/f8 stop at Z = 18.9928; at Z = 16.9928..18.9928 that's sensor_top_cut!
    bulkhead_y = 18.3948712011
    y_bk_f, y_bk_b = bulkhead_y, BACK_LAND_Y + 0.05
    xl_f = (45.16694 - 0.2588190 * y_bk_f) / 0.9659258
    xl_b = (45.16694 - 0.2588190 * y_bk_b) / 0.9659258
    profile("center_bulkhead_sec", [0, 0, FLOOR], [1, 0, 0], [0, 1, 0], [
        ((xl_f, y_bk_f),),
        ((WIDTH - xl_f, y_bk_f),),
        ((WIDTH - xl_b, y_bk_b),),
        ((xl_b, y_bk_b),),
        ((xl_f, y_bk_f),),
    ])
    add("solid.extrude", name="center_bulkhead_recess", sketch="center_bulkhead_sec",
        distance=RAIL_TOP - 3.0 - FLOOR, operation="cut", targets=[TARGET])

    for label, side in [("left", 1), ("right", -1)]:
        def mx_r(xv):
            return xv if side == 1 else WIDTH - xv
        # f19: 0.965926*x + 0.258819*y = 30.47465 (outer 15-deg wall); f20: u = 15.42394
        # Cut rear pocket Z = ceil_z..16.9928 from Y = 15.5732 to BACK_LAND_Y
        y_a, y_b = 15.5732, BACK_LAND_Y + 0.05
        x_19_b = (30.4746523 - 0.2588190 * y_b) / 0.9659258
        x_20_a = (15.4239372 + 0.5 * y_a) / c30
        x_19_20 = 27.15
        y_19_20 = (30.4746523 - 0.9659258 * x_19_20) / 0.2588190
        poly_up = [
            (mx_r(x_20_a), y_a),
            (mx_r(36.0), y_a),
            (mx_r(36.0), y_b),
            (mx_r(x_19_b), y_b),
            (mx_r(x_19_20), y_19_20),
        ]
        if side == -1:
            poly_up = list(reversed(poly_up))
        profile(f"{label}_upper_rear_relief_sec", [0, 0, 14.3788187273], [1, 0, 0], [0, 1, 0],
                [((x, y),) for (x, y) in poly_up] + [((poly_up[0][0], poly_up[0][1]),)])
        add("solid.extrude", name=f"{label}_upper_rear_relief", sketch=f"{label}_upper_rear_relief_sec",
            distance=RAIL_TOP - 3.0 - 14.3788187273, operation="cut", targets=[TARGET])

    # ---- 4. Four mounting ledges + Ø3 holes (front & rear, left & right) ----
    ledge_z = RAIL_TOP - 3.0
    for x, label, sign in [(10.5, "left", 1), (85.5, "right", -1)]:
        root_x = x - sign * 2.55
        for ly, lname in [(21.8865997586, "front"), (46.8865997586, "rear")]:
            profile(f"{label}_{lname}_ledge_section", [0, 0, ledge_z], [1, 0, 0], [0, 1, 0], [
                ((root_x, ly - 3.5),),
                ((x, ly - 3.5),),
                ((x + sign * 3.5, ly), (x, ly + 3.5)),
                ((root_x, ly + 3.5),),
                ((root_x, ly - 3.5),),
            ])
            add("solid.extrude", name=f"{label}_{lname}_ledge", sketch=f"{label}_{lname}_ledge_section",
                distance=3.0, operation="join", targets=[TARGET])
            drill(f"{label}_{lname}_ledge_hole", [x, ly, ledge_z - 0.1], "ledge_hole_d", 3.2)

    # ---- 5. Front & rear upper fastener pockets + stepped Ø3 vertical post holes ----
    for label, x, pocket_x in [("left", 4.0, -1.0), ("right", 92.0, 89.0)]:
        fy = 16.3522616471
        cut_box(f"{label}_front_fastener_pocket", [pocket_x, fy - 3.25, TOP - 8.0], [8.0, 6.5, 3.0])
        drill(f"{label}_front_post_hole", [x, fy, TOP - 15.0], "post_hole_d", 16.0)
        post_y = "chassis_depth-6.0209661695"
        cut_box(f"{label}_rear_fastener_pocket", [pocket_x, f"{post_y}-3.25", TOP - 8.0], [8.0, 6.5, 3.0])
        drill(f"{label}_rear_post_hole", [x, post_y, TOP - 15.0], "post_hole_d", 16.0)

    # ---- 6. Side windows + upper reliefs + transverse Ø3 rail holes ----
    profile("side_window_section", [-1, 0, 0], [0, 1, 0], [0, 0, 1], WINDOW)
    add("solid.extrude", name="side_windows", sketch="side_window_section",
        distance=98.0, operation="cut", targets=[TARGET])
    near_y, far_y = 28.5997284362, 40.4285320975
    for label, x, width in [("left", 4.0, 4.1), ("right", 87.9, 5.1)]:
        cut_box(f"{label}_window_upper_relief", [x, near_y, RAIL_TOP - 5.4],
                [width, far_y - near_y, 2.9])
    for label, y in [("front", near_y), ("rear", far_y)]:
        drill(f"{label}_rail_cross_holes", [-1, y, TOP - 6.5], "rail_cross_hole_d", 98.0, "X")

    # ---- 7. Front lower side pockets (R0.55 outer fillets) + Ø2 vertical pin holes ----
    for label, x0, x1, px in [("left", -0.5, 10.0, 5.0), ("right", 86.0, 96.5, 91.0)]:
        cut_box(f"{label}_lower_side_pocket", [x0, 9.64, 3.5], [x1 - x0, 5.0, 3.0])
        edge_x = 0.0 if label == "left" else WIDTH
        add("solid.fillet", name=f"{label}_lower_pocket_fillet", body=TARGET, radius="0.55 mm",
            tangent_chain=True, edges=[[edge_x, 9.64, 5.0], [edge_x, 14.64, 5.0], [edge_x, 12.14, 3.5], [edge_x, 12.14, 6.5]])
        drill(f"{label}_front_pin_hole", [px, 12.1298, 0.5], "pin_hole_d", 8.0)

    # ---- 8. Four Ø2.5 floor mounting holes ----
    for label, x, y, dp in [
        ("left_front", 20.0, 23.573188, False),
        ("right_front", 76.0, 23.573188, False),
        ("left_rear", 13.0, "chassis_depth-5 mm", True),
        ("right_rear", 83.0, "chassis_depth-5 mm", True),
    ]:
        p_name = "rear_floor_hole_d" if dp else "front_floor_hole_d"
        drill(f"{label}_floor_hole", [x, y, -0.5], p_name, 3.0)

    # ---- 9. Bottom L-cutouts & shallow front edge recesses ----
    for label, side in [("left", 1), ("right", -1)]:
        def mx(xv):
            return xv if side == 1 else WIDTH - xv
        bx0, bx1 = sorted((mx(0.9), mx(9.1)))
        cut_box(f"{label}_bottom_shallow_slot", [bx0, 1.0298, -0.1], [bx1 - bx0, 13.2, 0.6])
        sx0, sx1 = sorted((mx(1.0), mx(9.0)))
        profile(f"{label}_front_slot_section", [0, 0, 0.4], [1, 0, 0], [0, 1, 0],
                rounded_rect_pts(sx0, 1.1298, sx1, 9.1298, 1.0))
        add("solid.extrude", name=f"{label}_front_slot_cut", sketch=f"{label}_front_slot_section",
            distance=2.6, operation="cut", targets=[TARGET])
        # R0.55 roof fillet around front slot (Z = 3.0) — pick rear edge inside solid
        # (front Y=1.1298 is already past the 60° ramp at Z=3.0)
        # Skip until verified on ramp intersection; test directly:
        # add("solid.fillet", name=f"{label}_front_slot_roof_fillet", body=TARGET, radius="0.55 mm",
        #     tangent_chain=True, edges=[[mx(5.0), 9.1298, 3.0]])
        lx0, lx1 = sorted((mx(11.0), mx(16.0)))
        profile(f"{label}_floor_l_slot_section", [0, 0, -0.1], [1, 0, 0], [0, 1, 0],
                rounded_rect_pts(lx0, 4.1298, lx1, 24.1298, 1.0))
        add("solid.extrude", name=f"{label}_floor_l_slot_cut", sketch=f"{label}_floor_l_slot_section",
            distance=FLOOR + 0.2, operation="cut", targets=[TARGET])
        # Exact L-shaped front pocket (Z = 0..3.0): bridge X=9..11, Y=3.13..9.13 + leg X=11..16, Y=4.13..15.57
        # with convex R1.0 corners at (10, 3.13) and (10, 10.13) and concave R1.0 corner at (15, 5.13).
        s1 = 1.0 / math.sqrt(2.0)
        l_pts = [
            ((9.0, 3.1298),),
            ((10.0 - s1, 3.1298 + s1), (10.0, 4.1298)),
            ((15.0, 4.1298),),
            ((15.0 + s1, 5.1298 - s1), (16.0, 5.1298)),
            ((16.0, 15.5732),),
            ((11.0, 15.5732),),
            ((11.0, 10.1298),),
            ((10.0 + s1, 10.1298 - s1), (10.0, 9.1298)),
            ((9.0, 9.1298),),
            ((9.0, 3.1298),),
        ]
        if side == -1:
            # Mirror X about WIDTH/2 and reverse loop to preserve CCW orientation
            flat = [l_pts[0][0]]
            segs = []
            for seg in l_pts[1:]:
                if len(seg) == 1:
                    segs.append(((WIDTH - flat[-1][0], flat[-1][1]),))
                    flat.append(seg[0])
                else:
                    segs.append(((WIDTH - seg[0][0], seg[0][1]), (WIDTH - flat[-1][0], flat[-1][1])))
                    flat.append(seg[1])
            l_pts = [((WIDTH - flat[-1][0], flat[-1][1]),)] + list(reversed(segs))
        profile(f"{label}_front_l_pocket_section", [0, 0, -0.1], [1, 0, 0], [0, 1, 0], l_pts)
        add("solid.extrude", name=f"{label}_front_l_pocket_cut", sketch=f"{label}_front_l_pocket_section",
            distance=3.1, operation="cut", targets=[TARGET])
        # R0.55 roof fillet along the inner L-pocket ceiling (Z = 3.0)
        add("solid.fillet", name=f"{label}_l_pocket_roof_fillet", body=TARGET, radius="0.55 mm",
            tangent_chain=True, edges=[[mx(16.0), 10.0, 3.0]])

    # ---- 10. Two 30° front sensor tunnels + top pockets + angled outer lens flare ----
    c30 = math.sqrt(3.0) / 2.0
    for label, side, ceil_z in [("left", 1, 14.4788187273), ("right", -1, 14.5788187273)]:
        if side == 1:
            u_dir = [c30, -0.5, 0.0]
            d_dir = [0.5, c30, 0.0]
            orig = [0.0, 0.0, 0.0]
            cut_dir = "negative"
        else:
            u_dir = [-c30, -0.5, 0.0]
            d_dir = [-0.5, c30, 0.0]
            orig = [WIDTH, 0.0, 0.0]
            cut_dir = "positive"

        # Cut A: main 30° rounded-rectangle tunnel (u = 11.7140..30.2140, Z = FLOOR..ceil_z, R1.2)
        profile(f"{label}_sensor_tunnel_section", orig, u_dir, [0, 0, 1],
                rounded_rect_pts(11.7140, FLOOR, 30.2140, ceil_z, 1.2))
        add("solid.extrude", name=f"{label}_sensor_tunnel", sketch=f"{label}_sensor_tunnel_section",
            distance=42.0, direction=cut_dir, operation="cut", targets=[TARGET])

        # Cut A upper pocket (Z = ceil_z..18.9928, u = 13.5846..27.0599, d = 29.6118..44)
        orig_top = [orig[0] + d_dir[0] * 29.6118, orig[1] + d_dir[1] * 29.6118, 0.0]
        profile(f"{label}_sensor_top_cut_section", orig_top, u_dir, [0, 0, 1], [
            ((13.5846, ceil_z - 0.1),),
            ((27.0599, ceil_z - 0.1),),
            ((27.0599, RAIL_TOP - 1.0),),
            ((13.5846, RAIL_TOP - 1.0),),
            ((13.5846, ceil_z - 0.1),),
        ])
        add("solid.extrude", name=f"{label}_sensor_top_cut", sketch=f"{label}_sensor_top_cut_section",
            distance=15.0, direction=cut_dir, operation="cut", targets=[TARGET])

        # Cut B: exact outer lens flare built as a separate tool body:
        #   - extruded along f87 direction with R2.0 top corner arc (f85) already in sketch
        #   - trimmed to Y <= 15.5732
        #   - subtracted by the solid R3.0 cylinder (f89) along 30°
        #   - cut from TARGET
        nx_l, ny_l = 0.68165, -0.73168
        ln_l = math.hypot(nx_l, ny_l)
        nx_l, ny_l = nx_l / ln_l, ny_l / ln_l
        tx_l, ty_l = -ny_l, nx_l  # [0.73168, 0.68165] along f87 toward +Y
        x0_l = 3.71772 / 0.68165
        if side == 1:
            t_orig = [x0_l - 4.0 * tx_l, -4.0 * ty_l, 0.0]
            t_xdir = [nx_l, ny_l, 0.0]
            t_ydir = [0.0, 0.0, 1.0]
            ext_dir = "negative"  # cross(t_xdir, t_ydir) = [-ny_l, nx_l, 0]? Check below!
            # cross([nx, ny, 0], [0, 0, 1]) = [ny, -nx, 0] = [-tx, -ty, 0]!
            # So +t is direction="negative"!
            f89_base = [11.9967 - 8.0 * 0.5, 2.7105 - 8.0 * c30, 1.4703]
            f89_axis = [0.5, c30, 0.0]
            trim_x = -5.0
        else:
            t_orig = [WIDTH - (x0_l - 4.0 * tx_l), -4.0 * ty_l, 0.0]
            t_xdir = [-nx_l, ny_l, 0.0]
            t_ydir = [0.0, 0.0, 1.0]
            # cross([-nx, ny, 0], [0, 0, 1]) = [ny, nx, 0] = [-tx, tx? Wait: ny=-tx, nx=+ty -> [-tx, +ty, 0]!]
            # Wait: mirrored tangent is [-tx_l, +ty_l, 0]! So direction="positive"!
            ext_dir = "positive"
            f89_base = [WIDTH - 11.9967 + 8.0 * 0.5, 2.7105 - 8.0 * c30, 1.4703]
            f89_axis = [-0.5, c30, 0.0]
            trim_x = 55.0

        tool = f"{label}_lens_tool"
        r_top = 2.0
        s_top = r_top / math.sqrt(2.0)
        k_top = r_top - s_top
        w_max = 10.5
        z_bot = FLOOR - 0.5
        profile(f"{label}_lens_section", t_orig, t_xdir, t_ydir, [
            ((0.0, z_bot),),
            ((w_max, z_bot),),
            ((w_max, ceil_z),),
            ((r_top, ceil_z),),
            ((k_top, ceil_z - k_top), (0.0, ceil_z - r_top)),
            ((0.0, z_bot),),
        ])
        add("solid.extrude", name=f"{label}_lens_tool_ext", sketch=f"{label}_lens_section",
            distance=30.0, direction=ext_dir, body_name=tool)
        # Trim tool body to Y <= 15.5732
        add("solid.box", name=f"{label}_lens_trim_y", corner=[trim_x, 15.5732, -2.0],
            length=46.0, width=25.0, height=25.0, operation="cut", targets=[tool])
        # Subtract solid R3.0 cylinder (f89) from tool body
        add("solid.cylinder", name=f"{label}_lens_f89_cut", base=f89_base, diameter=6.0,
            height=30.0, axis=f89_axis, operation="cut", targets=[tool])
        # Trim the lower-left wedge outside f89's axis (u <= 9.0342, Z <= 4.4703)
        # so the tool sits cleanly on the apex of f89 (matches #3868 row 15) with no slit below f89.
        orig_u = [0.0, 0.0, 0.0] if side == 1 else [WIDTH, 0.0, 0.0]
        u_vec = [c30, -0.5, 0.0] if side == 1 else [-c30, -0.5, 0.0]
        d_ext = "negative" if side == 1 else "positive"
        profile(f"{label}_lens_wedge_sec", orig_u, u_vec, [0, 0, 1], [
            ((-2.0, -2.0),),
            ((9.0342, -2.0),),
            ((9.0342, 4.4703),),
            ((-2.0, 4.4703),),
            ((-2.0, -2.0),),
        ])
        add("solid.extrude", name=f"{label}_lens_wedge_trim", sketch=f"{label}_lens_wedge_sec",
            distance=25.0, direction=d_ext, operation="cut", targets=[tool])
        # Keep tool body >= FLOOR
        add("solid.box", name=f"{label}_lens_trim_floor", corner=[trim_x, -10.0, -2.0],
            length=46.0, width=30.0, height=FLOOR + 2.0, operation="cut", targets=[tool])
        # Apply R3.0 rolling-ball fillet (f88) along both edges of the f87 / (f89 + Z=4.4703) seam
        ex_f88 = 16.188 if side == 1 else WIDTH - 16.188
        ex_f88_front = 7.063 if side == 1 else WIDTH - 7.063
        add("solid.fillet", name=f"{label}_lens_f88_fillet", body=tool, radius="3.0 mm",
            tangent_chain=False, edges=[[ex_f88, 10.0, 4.470], [ex_f88_front, 1.5, 4.4703]])
        # Subtract tool body from TARGET
        add("solid.combine", name=f"{label}_lens_flare_cut", operation="cut",
            target=TARGET, tools=[tool])

        # Also cut Cut C (outer sensor shelf/rib relief behind Y=15.5732? No, f193 is u = 9.7140,
        # going back to Y = 18.8523 from Z = FLOOR to 16.9928! Let's check exact volume after Cut B!)
        # Front 60° ramp inclined Ø3 hole at (12, 16.323, 7.887) / (84, 16.323, 7.887)
        hx = 12.0 if side == 1 else WIDTH - 12.0
        drill(f"{label}_front_angled_hole", [hx, 16.323, 7.887],
              "front_angled_hole_d", 14.0, [0.0, -c30, 0.5])

    return commands


if __name__ == "__main__":
    print(json.dumps({"commands": build()}))
