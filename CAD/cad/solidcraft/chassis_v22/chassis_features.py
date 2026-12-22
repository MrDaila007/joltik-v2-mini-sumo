"""v22 chassis: original native build with the front sensor section replaced, plus the ballast seat.

Chassis frame = robot frame minus ORIGIN. Original CAD scripts are only imported, never edited.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "main_chassis"))
import build_main_chassis_native as native  # noqa: E402

ORIGIN = (1.0, 0.8660254, 3.0)
HEADING = 5.0        # deg toe-out (the original tunnels were 30)
LENS_OFFSET = 17.0   # lens pair centre from the robot centreline; 24 wanted, the weight boosts + their screws limit it
LENS_Y = 9.5         # lens face, chassis frame (original: 9.6)
HALF_W = 9.25        # tunnel half width; sensor casing is 18.06
BALLAST_SCREW_DX, BALLAST_SCREW_Y = 3.5, 14  # two screws side by side, chassis frame
CEIL = 14.5          # tunnel ceiling (original 14.48 / 14.58)


def sensor_frames():
    """(label, lens-face centre, lateral u pointing to the centreline, rearward d, extrude direction)."""
    s, c = math.sin(math.radians(HEADING)), math.cos(math.radians(HEADING))
    mid = native.WIDTH / 2
    return [("left", (mid - LENS_OFFSET, LENS_Y), (c, -s), (s, c), "negative"),
            ("right", (mid + LENS_OFFSET, LENS_Y), (-c, -s), (-s, c), "positive")]


def commands():
    all_cmds = native.build()
    cut = next(i for i, c in enumerate(all_cmds) if c["params"].get("name") == "left_sensor_tunnel_section")
    cmds = all_cmds[:cut]

    def add(command, **params):
        cmds.append({"command": command, "params": params})

    def prism(name, frame, d0, d1, u_half, z0, z1, r):
        _, (fx, fy), u, d, direction = frame
        add("sketch.create", name=name + "_sec", plane={"origin": [fx + d[0] * d0, fy + d[1] * d0, 0.0],
                                                        "x_dir": [u[0], u[1], 0.0], "y_dir": [0, 0, 1]})
        pts = native.rounded_rect_pts(-u_half, z0, u_half, z1, r)
        start, lines, arcs = pts[0][0], 0, 0
        for seg in pts[1:]:
            end = seg[-1]
            if len(seg) == 1:
                lines += 1
                add("sketch.line", points=[start, end])
                add("sketch.constraint.fix", entity=f"l{lines}")
            else:
                arcs += 1
                add("sketch.arc.three_point", start=start, through=seg[0], end=end)
                add("sketch.constraint.fix", entity=f"a{arcs}")
            start = end
        add("sketch.finish")
        add("solid.extrude", name=name, sketch=name + "_sec", distance=d1 - d0, direction=direction,
            operation="cut", targets=[native.TARGET])

    for frame in sensor_frames():
        label = frame[0]
        prism(f"{label}_sensor_tunnel", frame, -14.0, 19.0, HALF_W, native.FLOOR, CEIL, 1.2)
        prism(f"{label}_sensor_top_pocket", frame, 6.5, 21.0, 8.3, CEIL - 0.1, native.RAIL_TOP - 1.0, 0.05)
        hx = 12.0 if label == "left" else native.WIDTH - 12.0  # front plate screw pilot, unchanged
        add("solid.cylinder", name=f"{label}_front_angled_hole", base=[hx, 16.323, 7.887],
            diameter="front_angled_hole_d", height=14.0, axis=[0.0, -math.sqrt(3) / 2, 0.5],
            operation="cut", targets=[native.TARGET])

    # ballast seat: central pocket for the upper block, two clearance holes for the screws from below
    for name, value in (("ballast_block_w", 13), ("ballast_block_l", 17), ("ballast_block_h", 8),
                        ("ballast_y0", 9), ("ballast_screw_dx", BALLAST_SCREW_DX), ("ballast_screw_y", BALLAST_SCREW_Y),
                        ("ballast_hole_d", 3.4), ("ballast_gap", 0.1)):
        add("parameters.add", name=name, expression=f"{value} mm")
    add("solid.box", name="ballast_pocket", operation="cut", targets=[native.TARGET],
        corner=[f"chassis_width/2 - ballast_block_w/2 - ballast_gap", "ballast_y0 - ballast_gap", "floor_thickness"],
        length="ballast_block_w + 2*ballast_gap", width="ballast_block_l + 2*ballast_gap",
        height="ballast_block_h + ballast_gap")
    for n, sign in ((1, "-"), (2, "+")):
        add("solid.cylinder", name=f"ballast_hole_{n}", operation="cut", targets=[native.TARGET],
            base=[f"chassis_width/2 {sign} ballast_screw_dx", "ballast_screw_y", -1], diameter="ballast_hole_d", height="floor_thickness + 2 mm")
    return cmds
