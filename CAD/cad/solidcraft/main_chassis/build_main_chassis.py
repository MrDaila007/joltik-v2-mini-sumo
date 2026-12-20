#!/usr/bin/env python3
"""Emit the SolidCraft script for Main_1 on top of the isolated source STEP.

Pipe the output to solidcraft-cli run - --in <Cut-Extrude10.step> --save main_chassis.sc.
The source is in assembly coordinates. The front retains its compound passages.
"""

import json
import math


ORIGIN = (622.1123884806151, -1313.0364662445152, 859.9585297210882)
SEAM = 24.85  # Between the front floor bores and the rail windows.
REAR = 55.4285320975
TOP = 23.9928187273
FLOOR = 1.8788187273
RAIL_TOP = TOP - 4
TARGET = "main_chassis"

# Side window as measured on the left outer rail face. Each arc contains a
# measured midpoint. The short arcs preserve the source's stepped corner trim.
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


def build():
    commands = []

    def add(command, **params):
        commands.append({"command": command, "params": params})

    def profile(name, origin, x_dir, y_dir, points):
        add("sketch.create", name=name, plane=dict(origin=origin, x_dir=x_dir, y_dir=y_dir))
        assert points[0][0] == points[-1][-1], name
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
            add("sketch.constraint.fix", entity=entity)
            start = end
        add("sketch.finish")

    def cut_box(name, corner, lengths):
        add("solid.box", name=name, corner=corner, length=lengths[0], width=lengths[1],
            height=lengths[2], operation="cut", targets=[TARGET])

    def drill(name, base, diameter, height, axis="Z"):
        add("solid.cylinder", name=name, base=base, diameter=diameter, height=height,
            axis=axis, operation="cut", targets=[TARGET])

    for name, value, comment in [
        ("chassis_depth", REAR, "Overall front-to-rear depth"),
        ("rear_floor_hole_d", 2.5, "Rear floor mounting holes"),
        ("rear_ledge_hole_d", 3, "Rear ledge mounting holes"),
        ("rear_post_hole_d", 3, "Rear post mounting holes"),
        ("rail_cross_hole_d", 3, "Side-wall transverse holes"),
    ]:
        add("parameters.add", name=name, expression=f"{value} mm", comment=comment)
    add("solid.move", bodies=["Cut-Extrude10"], translate=[-a for a in ORIGIN],
        name="locate_imported_chassis")
    add("solid.split_body", body="Cut-Extrude10", trim_planes=[dict(origin=[0, SEAM, 0], normal=[0, 1, 0])],
        trim_piece=dict(sides=[False]), name="retain_front_passages")
    add("body.rename", body="Cut-Extrude10", name=TARGET)

    arc = 0.55 / math.sqrt(2)
    shoulder = TOP - 22.45
    profile("rear_rail_and_floor_section", [0, SEAM, 0], [1, 0, 0], [0, 0, 1], [
        ((0, 0),), ((96, 0),), ((96, TOP),), ((88, TOP),), ((88, shoulder),),
        ((87.45 + arc, shoulder - arc), (87.45, shoulder - 0.55)),
        ((87.45, FLOOR),), ((8.55, FLOOR),), ((8.55, shoulder - 0.55),),
        ((8.55 - arc, shoulder - arc), (8, shoulder)),
        ((8, TOP),), ((0, TOP),), ((0, 0),),
    ])
    add("solid.extrude", name="rear_rails_and_floor", sketch="rear_rail_and_floor_section",
        distance=f"chassis_depth-{SEAM} mm", direction="negative", body_name="rear_stock")
    add("solid.combine", name="join_front_to_rear", target=TARGET, tools=["rear_stock"], operation="join")

    step_y = 43.3865997586
    round_y = step_y - 1
    profile("rail_top_step_section", [-1, 0, 0], [0, 1, 0], [0, 0, 1], [
        ((SEAM, RAIL_TOP),), ((round_y, RAIL_TOP),),
        ((round_y + math.sqrt(0.5), RAIL_TOP + 1 - math.sqrt(0.5)), (step_y, RAIL_TOP + 1)),
        ((step_y, TOP + 1),), ((SEAM, TOP + 1),), ((SEAM, RAIL_TOP),),
    ])
    add("solid.extrude", name="lower_rail_shelves", sketch="rail_top_step_section",
        distance=98, operation="cut", targets=[TARGET])

    ledge_height = RAIL_TOP - 3
    for x, label, sign in [(10.5, "left", 1), (85.5, "right", -1)]:
        root_x = x - sign * 2.55
        front_y = 21.8865997586
        protrusion = math.sqrt(3.5**2 - (SEAM - front_y)**2)
        end_y = front_y + 3.5
        theta = (math.asin((SEAM - front_y) / 3.5) + math.pi / 2) / 2
        profile(f"{label}_front_ledge_section", [0, 0, ledge_height], [1, 0, 0], [0, 1, 0], [
            ((root_x, SEAM),), ((x + sign * protrusion, SEAM),),
            ((x + sign * 3.5 * math.cos(theta), front_y + 3.5 * math.sin(theta)), (x, end_y)),
            ((root_x, end_y),), ((root_x, SEAM),),
        ])
        add("solid.extrude", name=f"{label}_front_ledge_extension", sketch=f"{label}_front_ledge_section",
            distance=3, operation="join", targets=[TARGET])

        y = 46.8865997586
        cut_bottom, cut_top = y - 3.5, y + 3.5
        profile(f"{label}_rear_ledge_section", [0, 0, ledge_height], [1, 0, 0], [0, 1, 0], [
            ((root_x, cut_bottom),), ((x, cut_bottom),), ((x + sign * 3.5, y), (x, cut_top)),
            ((root_x, cut_top),), ((root_x, cut_bottom),),
        ])
        add("solid.extrude", name=f"{label}_rear_ledge", sketch=f"{label}_rear_ledge_section",
            distance=3, operation="join", targets=[TARGET])
        drill(f"{label}_rear_ledge_hole", [x, y, ledge_height - 0.1], "rear_ledge_hole_d", 3.2)

    profile("side_window_section", [-1, 0, 0], [0, 1, 0], [0, 0, 1], WINDOW)
    add("solid.extrude", name="side_windows", sketch="side_window_section",
        distance=98, operation="cut", targets=[TARGET])
    near_y, far_y = 28.5997284362, 40.4285320975
    for label, x, width in [("left", 4, 4.1), ("right", 87.9, 5.1)]:
        cut_box(f"{label}_window_upper_relief", [x, near_y, RAIL_TOP - 5.4],
                [width, far_y - near_y, 2.9])
    for label, y in [("front", near_y), ("rear", far_y)]:
        drill(f"{label}_rail_cross_holes", [-1, y, TOP - 6.5], "rail_cross_hole_d", 98, "X")

    post_y = "chassis_depth-6.0209661695"
    for label, x, pocket_x, pocket_length, floor_x in [
        ("left", 4, -1, 8, 13),
        ("right", 92, 89, 8, 83),
    ]:
        cut_box(f"{label}_rear_fastener_pocket", [pocket_x, f"{post_y}-3.25", TOP - 8],
                [pocket_length, 6.5, 3])
        drill(f"{label}_rear_post_hole", [x, post_y, TOP - 15], "rear_post_hole_d", 16)
        drill(f"{label}_rear_floor_hole", [floor_x, "chassis_depth-5 mm", -0.5],
              "rear_floor_hole_d", 3)
    return commands


if __name__ == "__main__":
    print(json.dumps(build()))
