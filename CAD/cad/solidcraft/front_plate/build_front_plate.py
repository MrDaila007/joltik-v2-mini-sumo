#!/usr/bin/env python3
"""Build the Joltik V2 front plate as a parametric SolidCraft command script."""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DXF = ROOT / "CUT" / "Front_plate_9-20mm_motor_spacer_1mm.DXF"
OUT = Path(__file__).resolve().parent / "front_plate.json"

# Measured from Boss-Extrude1. The matching DXF outline is 2 mm taller;
# window and hole coordinates below are that outline shifted onto the 3D plate.
WIDTH = 98.0
HEIGHT = 45.3558443304
THICKNESS = 1.0
HOLE_D = 3.0
HOLE_R = 1.5
HOLE_Y = 21.9917077806
HOLE_X1 = 13.0
HOLE_X2 = 85.0
DXF_ORIGIN = (6.3107556512, 165.6982166938)
DXF_BOTTOM_TRIM = 2.0
JOIN_TOL = 1e-4


def parse_dxf(path: Path) -> list[dict]:
    text = path.read_text(errors="replace").splitlines()
    ents: list[dict] = []
    i = 0
    while i < len(text) - 1:
        if text[i].strip() == "0":
            typ = text[i + 1].strip()
            if typ in ("LINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE"):
                rec: dict = {"type": typ}
                j = i + 2
                while j < len(text) - 1 and text[j].strip() != "0":
                    rec.setdefault(text[j].strip(), []).append(text[j + 1].strip())
                    j += 2
                ents.append(rec)
                i = j
                continue
        i += 1
    return ents


def to_plate(x: float, y: float) -> tuple[float, float]:
    return (x - DXF_ORIGIN[0], y - DXF_ORIGIN[1] - DXF_BOTTOM_TRIM)


def entity_cy(ent: dict) -> float:
    if ent["type"] == "LINE":
        return 0.5 * (float(ent["20"][0]) + float(ent["21"][0]))
    if ent["type"] in ("ARC", "CIRCLE", "ELLIPSE"):
        return float(ent["20"][0])
    ys = [float(y) for y in ent.get("20", [])] + [float(y) for y in ent.get("21", [])]
    return sum(ys) / len(ys)


def ellipse_point(cx, cy, mx, my, ratio, t):
    major = math.hypot(mx, my)
    ux, uy = mx / major, my / major
    vx, vy = -uy, ux
    minor = ratio * major
    return (
        cx + major * math.cos(t) * ux + minor * math.sin(t) * vx,
        cy + major * math.cos(t) * uy + minor * math.sin(t) * vy,
    )


def ellipse_arc_splines(cx, cy, mx, my, ratio, t0, t1):
    sweep = t1 - t0
    while sweep <= 0:
        sweep += 2.0 * math.pi
    pieces = max(1, math.ceil(sweep / (0.5 * math.pi) - 1e-12))
    curves = []
    major = math.hypot(mx, my)
    ux, uy = mx / major, my / major
    vx, vy = -uy, ux
    minor = ratio * major

    def map_uv(u, v):
        return (
            cx + major * u * ux + minor * v * vx,
            cy + major * u * uy + minor * v * vy,
        )

    for i in range(pieces):
        a0 = t0 + sweep * i / pieces
        a1 = t0 + sweep * (i + 1) / pieces
        half = 0.5 * (a1 - a0)
        mid = 0.5 * (a0 + a1)
        scale = 1.0 / math.cos(half)
        p0 = map_uv(math.cos(a0), math.sin(a0))
        p1 = map_uv(math.cos(mid) * scale, math.sin(mid) * scale)
        p2 = map_uv(math.cos(a1), math.sin(a1))
        curves.append(
            {
                "kind": "spline",
                "points": [p0, p1, p2],
                "degree": 2,
                "knots": [0.0, 0.0, 0.0, 1.0, 1.0, 1.0],
                "weights": [1.0, math.cos(half), 1.0],
                "start": p0,
                "end": p2,
            }
        )
    return curves


def reverse_knots(knots: list[float]) -> list[float]:
    lo, hi = knots[0], knots[-1]
    return [hi - (k - lo) for k in reversed(knots)]


def flip_curve(curve: dict) -> dict:
    flipped = dict(curve)
    flipped["start"], flipped["end"] = curve["end"], curve["start"]
    if curve["kind"] == "spline":
        flipped["points"] = list(reversed(curve["points"]))
        flipped["knots"] = reverse_knots(curve["knots"])
        if curve["weights"] is not None:
            flipped["weights"] = list(reversed(curve["weights"]))
    return flipped


def window_curves(ents: list[dict]) -> list[dict]:
    curves = []
    hole_arcs = []
    for ent in ents:
        cy = entity_cy(ent)
        if not (165.0 < cy < 214.0):
            continue
        if ent["type"] == "LINE":
            a = to_plate(float(ent["10"][0]), float(ent["20"][0]))
            b = to_plate(float(ent["11"][0]), float(ent["21"][0]))
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            if abs(length - 98.0) < 1e-6 or abs(length - 47.3558443304) < 1e-4:
                continue
            curves.append({"kind": "line", "start": a, "end": b})
        elif ent["type"] == "ARC":
            # The DXF R1.5 arcs are the long hole walls. Each window closes on
            # the complementary short arc of the same circle, measured on the body.
            radius = float(ent["40"][0])
            if abs(radius - HOLE_R) < 1e-6:
                hole_arcs.append(ent)
            continue
        elif ent["type"] == "SPLINE":
            ctrl = [to_plate(float(x), float(y)) for x, y in zip(ent["10"], ent["20"])]
            curves.append(
                {
                    "kind": "spline",
                    "points": ctrl,
                    "degree": int(ent["71"][0]),
                    "knots": [float(k) for k in ent["40"]],
                    "weights": None,
                    "start": ctrl[0],
                    "end": ctrl[-1],
                }
            )
        elif ent["type"] == "ELLIPSE":
            cx, cy_e = to_plate(float(ent["10"][0]), float(ent["20"][0]))
            mx, my = float(ent["11"][0]), float(ent["21"][0])
            ratio = float(ent["40"][0])
            t0 = float(ent["41"][0])
            t1 = float(ent["42"][0])
            curves.extend(ellipse_arc_splines(cx, cy_e, mx, my, ratio, t0, t1))
    if len(hole_arcs) != 2:
        raise RuntimeError(f"expected 2 hole arcs in the matching outline, got {len(hole_arcs)}")
    return curves


def dist(a, b) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def on_hole(point, center) -> bool:
    return abs(dist(point, center) - HOLE_R) < 1e-4


def close_with_hole_arcs(curves: list[dict]) -> list[dict]:
    """Join each open window to the short R1.5 arc that the 3D body uses."""
    centers = [(HOLE_X1, HOLE_Y), (HOLE_X2, HOLE_Y)]
    unused = curves[:]
    closed = []
    while unused:
        loop = [unused.pop(0)]
        changed = True
        while changed:
            changed = False
            end = loop[-1]["end"]
            start = loop[0]["start"]
            for i, curve in enumerate(unused):
                if dist(curve["start"], end) < JOIN_TOL:
                    loop.append(curve)
                    unused.pop(i)
                    changed = True
                    break
                if dist(curve["end"], end) < JOIN_TOL:
                    loop.append(flip_curve(curve))
                    unused.pop(i)
                    changed = True
                    break
                if dist(curve["end"], start) < JOIN_TOL:
                    loop.insert(0, curve)
                    unused.pop(i)
                    changed = True
                    break
                if dist(curve["start"], start) < JOIN_TOL:
                    loop.insert(0, flip_curve(curve))
                    unused.pop(i)
                    changed = True
                    break
        gap_start = loop[0]["start"]
        gap_end = loop[-1]["end"]
        if dist(gap_start, gap_end) > 0.01:
            center = None
            for candidate in centers:
                if on_hole(gap_start, candidate) and on_hole(gap_end, candidate):
                    center = candidate
                    break
            if center is None:
                raise RuntimeError(
                    f"open window loop, gap {dist(gap_start, gap_end)}"
                )
            loop.append(
                {
                    "kind": "arc",
                    "center": center,
                    "start": gap_end,
                    "end": gap_start,
                }
            )
        closed.extend(loop)
    return closed


def chain_loops(curves: list[dict]) -> list[list[dict]]:
    unused = curves[:]
    loops = []
    while unused:
        loop = [unused.pop(0)]
        changed = True
        while changed:
            changed = False
            end = loop[-1]["end"]
            start = loop[0]["start"]
            for i, curve in enumerate(unused):
                if dist(curve["start"], end) < JOIN_TOL:
                    loop.append(curve)
                    unused.pop(i)
                    changed = True
                    break
                if dist(curve["end"], end) < JOIN_TOL:
                    loop.append(flip_curve(curve))
                    unused.pop(i)
                    changed = True
                    break
                if dist(curve["end"], start) < JOIN_TOL:
                    loop.insert(0, curve)
                    unused.pop(i)
                    changed = True
                    break
                if dist(curve["start"], start) < JOIN_TOL:
                    loop.insert(0, flip_curve(curve))
                    unused.pop(i)
                    changed = True
                    break
        if dist(loop[0]["start"], loop[-1]["end"]) > 0.01:
            raise RuntimeError(f"open window loop, gap {dist(loop[0]['start'], loop[-1]['end'])}")
        # Snap each joint so sketch connect sees identical endpoints.
        for i, curve in enumerate(loop):
            nxt = loop[(i + 1) % len(loop)]
            joint = curve["end"]
            curve["end"] = joint
            nxt["start"] = joint
            if curve["kind"] == "spline":
                curve["points"] = list(curve["points"])
                curve["points"][-1] = joint
            if nxt["kind"] == "spline":
                nxt["points"] = list(nxt["points"])
                nxt["points"][0] = joint
        loops.append(loop)
    return loops


def arc_clockwise(center, start, end) -> bool:
    a0 = math.atan2(start[1] - center[1], start[0] - center[0])
    a1 = math.atan2(end[1] - center[1], end[0] - center[0])
    ccw = (a1 - a0) % (2.0 * math.pi)
    return ccw > math.pi


def cmd(command: str, **params) -> dict:
    return {"command": command, "params": params}


def build() -> dict:
    loops = chain_loops(close_with_hole_arcs(window_curves(parse_dxf(DXF))))
    if len(loops) != 2:
        raise RuntimeError(f"expected 2 window loops, got {len(loops)}")

    commands = [
        cmd(
            "parameters.add",
            name="width",
            expression=f"{WIDTH} mm",
            comment="Plate width. Measured 98.000 mm. Keep above 90 mm.",
            favorite=True,
        ),
        cmd(
            "parameters.add",
            name="height",
            expression=f"{HEIGHT} mm",
            comment="Plate height in its own plane. Measured 45.356 mm. Keep above 30 mm.",
            favorite=True,
        ),
        cmd(
            "parameters.add",
            name="thickness",
            expression=f"{THICKNESS} mm",
            comment="Sheet thickness. Measured 1.000 mm. Keep 0.5 mm or more.",
            favorite=True,
        ),
        cmd(
            "parameters.add",
            name="hole_d",
            expression=f"{HOLE_D} mm",
            comment="Front fastener hole diameter. Measured 3.000 mm.",
            favorite=True,
        ),
        cmd(
            "parameters.add",
            name="hole_x1",
            expression=f"{HOLE_X1} mm",
            comment="Left hole centre from the left edge. Measured 13.000 mm.",
        ),
        cmd(
            "parameters.add",
            name="hole_x2",
            expression=f"{HOLE_X2} mm",
            comment="Right hole centre from the left edge. Measured 85.000 mm.",
        ),
        cmd(
            "parameters.add",
            name="hole_y",
            expression=f"{HOLE_Y} mm",
            comment="Hole centre height from the lower edge. Measured 21.992 mm.",
        ),
        cmd(
            "parameters.add",
            name="mount_angle",
            expression="60 deg",
            comment="Turn about X that puts the plate in the assembly tilt. Measured 60 deg from XY.",
        ),
        cmd("sketch.create", plane="XY", name="plate_outline"),
        cmd(
            "sketch.rectangle.two_point",
            p0=[0, 0],
            p1=[WIDTH, HEIGHT],
        ),
        cmd("sketch.dimension", entities=["l1"], value="width"),
        cmd("sketch.dimension", entities=["l2"], value="height"),
        cmd("sketch.finish"),
        cmd(
            "solid.extrude",
            distance="thickness",
            name="front_plate_blank",
            body_name="front_plate",
        ),
        cmd("sketch.create", plane="XY", name="sensor_windows", offset="thickness"),
    ]

    curve_ids = []
    line_n = spline_n = arc_n = 0
    for loop in loops:
        for curve in loop:
            if curve["kind"] == "line":
                commands.append(
                    cmd(
                        "sketch.line",
                        points=[list(curve["start"]), list(curve["end"])],
                        infer=False,
                    )
                )
                line_n += 1
                curve_ids.append(f"l{line_n}")
            elif curve["kind"] == "arc":
                commands.append(
                    cmd(
                        "sketch.arc.center_point",
                        center=list(curve["center"]),
                        start=list(curve["start"]),
                        end=list(curve["end"]),
                        clockwise=arc_clockwise(curve["center"], curve["start"], curve["end"]),
                    )
                )
                arc_n += 1
                curve_ids.append(f"a{arc_n}")
            else:
                params = {
                    "points": [list(p) for p in curve["points"]],
                    "degree": curve["degree"],
                    "knots": curve["knots"],
                }
                if curve["weights"] is not None:
                    params["weights"] = curve["weights"]
                commands.append(cmd("sketch.spline.control_knots", **params))
                spline_n += 1
                curve_ids.append(f"s{spline_n}")

    commands += [
        cmd("sketch.constraint.fix", entities=curve_ids),
        cmd("sketch.finish"),
        cmd(
            "solid.extrude",
            distance="thickness + 1 mm",
            direction="negative",
            operation="cut",
            name="sensor_window_cut",
            targets=["front_plate"],
        ),
        cmd("sketch.create", plane="XY", name="mount_holes", offset="thickness"),
        cmd("sketch.circle.center", center=[HOLE_X1, HOLE_Y], diameter=HOLE_D),
        cmd("sketch.circle.center", center=[HOLE_X2, HOLE_Y], diameter=HOLE_D),
        cmd("sketch.dimension", entities=["origin", "c1.center"], type="horizontal", value="hole_x1"),
        cmd("sketch.dimension", entities=["origin", "c1.center"], type="vertical", value="hole_y"),
        cmd("sketch.dimension", entities=["origin", "c2.center"], type="horizontal", value="hole_x2"),
        cmd("sketch.dimension", entities=["origin", "c2.center"], type="vertical", value="hole_y"),
        cmd("sketch.dimension", entities=["c1"], type="diameter", value="hole_d"),
        cmd("sketch.dimension", entities=["c2"], type="diameter", value="hole_d"),
        cmd("sketch.finish"),
        cmd(
            "solid.extrude",
            distance="thickness + 1 mm",
            direction="negative",
            operation="cut",
            name="mount_hole_cut",
            targets=["front_plate"],
        ),
        cmd(
            "solid.move",
            bodies=["front_plate"],
            axis=[1, 0, 0],
            angle="mount_angle",
            origin=[0, 0, 0],
            name="assembly_tilt",
        ),
    ]
    return {
        "commands": commands,
        "window_loops": len(loops),
        "window_curves": sum(len(loop) for loop in loops),
        "curve_ids": curve_ids,
    }


def main() -> None:
    script = build()
    payload = {"commands": script["commands"]}
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"wrote {OUT}")
    print(f"window loops {script['window_loops']} curves {script['window_curves']}")
    print("curve ids", " ".join(script["curve_ids"]))


if __name__ == "__main__":
    main()
