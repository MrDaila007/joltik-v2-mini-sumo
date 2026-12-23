#!/usr/bin/env python3
"""Build the v22 top parts (copies; originals are only read). All inputs below are in robot frame mm.

Frame: base_plate bbox minimum = (0,0,0), +X width, +Y rear, +Z up.
Usage: python3 build_v22.py [part ...]
"""
import json, subprocess, sys
from pathlib import Path

SC = Path(__file__).resolve().parents[1]
CLI = ["flatpak", "run", f"--filesystem={SC.parents[2]}", "--command=solidcraft-cli", "io.tangencylabs.solidcraft"]
FAR = 60  # cut-through overshoot
sys.path.insert(0, str(SC / "chassis_v22"))
import chassis_features  # noqa: E402


def part(t=(0, 0, 0)):
    cmds = []

    def box(x0, x1, y0, y1, z0, z1, op, name):
        cmds.append({"command": "solid.box", "params": {
            "corner": [x0 - t[0], y0 - t[1], z0 - t[2]], "length": x1 - x0, "width": y1 - y0,
            "height": z1 - z0, "operation": op, "name": name}})

    def cyl(x, y, z0, z1, d, op, name):
        cmds.append({"command": "solid.cylinder", "params": {
            "base": [x - t[0], y - t[1], z0 - t[2]], "diameter": d, "height": z1 - z0,
            "operation": op, "name": name}})

    return cmds, box, cyl


def top_deck():
    c, box, cyl = part((1.0, 14.735, 26.993))
    z0, z1, z2 = 26.993, 27.993, 28.993  # underside, today's top face, 2 mm deck top
    for n, x0, x1, y0, y1 in (("rail_left", 1, 9, 55, 61), ("rail_right", 89, 97, 55, 61),
                              ("rear_crossbar", 1, 97, 60.8, 68)):
        box(x0, x1, y0, y1, z0, z2, "join", n)
    for x in (27.603, 71.503):
        cyl(x, 64.445, z0 - 1, z2 + 1, 3.0, "cut", f"servo_screw_{int(x)}")
    box(33.753, 41.753, 66.286, 69.286, z0 - 1, z2 + 1, "cut", "servo_wire_slot")
    box(8.8, 89.2, 20.2, 60.8, z0 - 1, z2 + 1, "cut", "board_opening")
    box(89.19, 90.5, 30, 41, z0 - 1, z2 + 1, "cut", "usb_overhang_notch")
    box(10, 22, 60.7, 63, z0 - 1, z2 + 1, "cut", "switch_knob_notch")
    box(28, 50, 60.7, 62.5, z0 - 1, z2 + 1, "cut", "motor_wire_notch")
    box(36, 60, 16.5, 20.3, z0 - 1, z2 + 1, "cut", "sensor_cable_notch")
    box(0, 98, 10, 20.2, z1, z2 + 1, "cut", "front_strip_1mm")
    box(89.2, 98, 28.5, 42.5, z1, z2 + 1, "cut", "usb_plug_recess")
    for n, x0 in (("rib_left", 1.0), ("rib_right", 94.5)):
        box(x0, x0 + 2.5, 54.2, 68, z2, z2 + 4, "join", n)
    for x in (4.0, 94.2):
        cyl(x, 24, z2, 33, 5.6, "join", f"cover_boss_{int(x)}")
        cyl(x, 24, 27.5, 33.1, 2.1, "cut", f"cover_pilot_{int(x)}")
    c.append({"command": "body.rename", "params": {"body": "top_plate", "name": "top_deck"}})
    return c, SC / "top_plate/top_plate.sc", ["--param", "thickness=2 mm"]


def cover():
    c, box, cyl = part()
    z = 28.993  # sits on the deck
    box(8.2, 90.1, 20.2, 46.5, z, 44, "new", "hump")
    box(8.2, 90.1, 45, 61.5, z, 34.5, "join", "low_deck")
    box(9.4, 88.9, 21.4, 45, z - 1, 42, "cut", "hump_cavity")
    box(9.4, 88.9, 44.9, 60, z - 1, 33, "cut", "low_cavity")
    # XT30 guard: walls first, then the plug opening
    box(8.2, 9.4, 40, 54.5, 34, 46, "join", "xt30_wall_left")
    box(27, 28.5, 40, 54.5, 33, 46, "join", "xt30_wall_right")
    box(8.2, 28.5, 53, 54.5, 33, 46, "join", "xt30_wall_rear")
    box(9.4, 27, 40, 53, 32.9, FAR, "cut", "xt30_opening")
    box(36, 60, 20, 21.6, z - 1, 38, "cut", "cable_notch")
    box(22.5, 54.5, 27.5, 37.5, 40, FAR, "cut", "oled_window")
    box(20.5, 56.5, 25.5, 39.5, 43, FAR, "cut", "oled_pane_recess")
    box(49, 68, 49, 62, z - 1, FAR, "cut", "key_slot")
    cyl(73.7, 53.8, 34.4, 36, 10.8, "join", "tsop_guard")
    cyl(73.7, 53.8, 32, FAR, 9.0, "cut", "tsop_window")
    # Y 49 (not 52) so the J_SERVO2 plug (Y 49.7..52.3) fits; board Y 113.5 -> robot Y 51.0
    box(78.5, 88.9, 49, 56.5, 32, FAR, "cut", "hc06_slot")
    # flag-servo headers: J_SERVO1 at robot X 79.7..87.7, Y 54.8..57.4 (routed board c07667d), covered with hc06_slot
    box(74, 88.9, 55.5, 60, 32, FAR, "cut", "servo_header_slot")
    box(87, 92, 28.5, 42.5, z - 1, 36, "cut", "usb_slot")
    # recessed power switch pocket, open from the top
    box(9.4, 23, 57.7, 62, z - 1, FAR, "cut", "switch_pocket")
    box(23, 24.5, 57.7, 64.5, z, 33, "join", "pocket_wall_right")
    box(8.2, 9.4, 61, 64.5, z, 33, "join", "pocket_wall_left")
    box(8.2, 24.5, 63, 64.5, z, 33, "join", "pocket_wall_rear")
    # screw tabs: rear on the existing plate holes, front on the deck bosses
    for n, x0, x1, hx in (("tab_rear_left", 2, 8.4, 5.0), ("tab_rear_right", 89.9, 96, 93.0)):
        box(x0, x1, 46.5, 54, z, z + 2, "join", n)
        cyl(hx, 50.27, z - 1, z + 3, 3.2, "cut", n + "_hole")
    for n, x0, x1, hx in (("tab_front_left", 1.2, 8.4, 4.0), ("tab_front_right", 89.9, 97, 94.2)):
        box(x0, x1, 21, 27, 33, 35, "join", n)
        cyl(hx, 24, 32, 36, 2.8, "cut", n + "_hole")
    c.append({"command": "body.rename", "params": {"body": "Body1", "name": "electronics_cover"}})
    return c, None, []


def chassis():
    c, box, cyl = part(chassis_features.ORIGIN)
    c.extend(chassis_features.commands())
    ledge = 22.993
    for x in (11.5, 86.5):
        for y in (22.75, 47.76):
            cyl(x, y, ledge - 0.01, ledge + 2, 5.0, "join", f"pcb_boss_{int(x)}_{int(y)}")
            cyl(x, y, ledge - 1, ledge + 3, 3.0, "cut", f"pcb_hole_{int(x)}_{int(y)}")
    box(8.7, 9.02, 19.7, 57, ledge, 28, "cut", "board_clearance_left")
    box(88.98, 89.3, 19.7, 57, ledge, 28, "cut", "board_clearance_right")
    box(42.5, 55.5, 14, 20, 12, 28, "cut", "sensor_cable_notch")  # narrowed: tunnels moved inboard
    box(9.0, 16.9, 40.5, 45.8, ledge - 0.5, ledge + 0.01, "cut", "d1_relief")  # DRV8874 D1 hangs 2.24 below
    return c, None, []


def logo_backing():
    c, box, _ = part((5.0, 15.2956, 27.9928))
    box(36, 60, 16.5, 22, 27, 37, "cut", "sensor_cable_notch")
    return c, SC / "logo_backing/logo_backing.sc", []


def charger_port():
    c, box, _ = part((20.5, 56.30067, 17.99282))
    box(19, 79, 54, 81.2, 16, 29, "cut", "arms_off_option_B")
    return c, SC / "charger_port/charger_port.sc", []


def ballast_floor():
    """Steel (or tungsten) plate under the chassis floor, inside the base plate front opening."""
    c, box, cyl = part()
    box(33.5, 64.5, 4, 21.5, 0, 3, "new", "ballast_floor")
    y = chassis_features.BALLAST_SCREW_Y + chassis_features.ORIGIN[1]
    for n, x in enumerate((49 - chassis_features.BALLAST_SCREW_DX, 49 + chassis_features.BALLAST_SCREW_DX)):
        cyl(x, y, -1, 4, 3.4, "cut", f"screw_{n}")
        c.append({"command": "solid.cone", "params": {"base": [x, y, -0.01], "diameter": 6.4, "top_diameter": 3.4,
                  "height": 1.51, "operation": "cut", "name": f"countersink_{n}"}})
    c.append({"command": "body.rename", "params": {"body": "Body1", "name": "ballast_floor"}})
    return c, None, []


def ballast_block():
    """Block on the floor between the front sensors; tapped M3, clamps the floor to ballast_floor."""
    c, box, cyl = part()
    y0 = 9 + chassis_features.ORIGIN[1]
    z0 = chassis_features.ORIGIN[2] + chassis_features.native.FLOOR
    box(42.5, 55.5, y0, y0 + 17, z0, z0 + 8, "new", "ballast_block")
    y = chassis_features.BALLAST_SCREW_Y + chassis_features.ORIGIN[1]
    for n, x in enumerate((49 - chassis_features.BALLAST_SCREW_DX, 49 + chassis_features.BALLAST_SCREW_DX)):
        cyl(x, y, z0 - 1, z0 + 9, 2.5, "cut", f"tap_{n}")
    c.append({"command": "body.rename", "params": {"body": "Body1", "name": "ballast_block"}})
    return c, None, []


def weight_shim():
    """Same outline and screw holes as the weight boost, 4 mm, stacked on it under longer screws."""
    rename = [{"command": "body.rename", "params": {"body": "weight_boost", "name": "weight_shim"}}]
    return rename, SC / "weight_boost/weight_boost.sc", ["--param", "thickness=4 mm"]


def board_proxies():
    """Parts that have no 3D model in the board STEP (all sizes assumed, from the packaging plan)."""
    c, box, _ = part()
    top = 26.6
    for n, b in {
        "rp2040_headers": (66, 86, 27, 29.5, top, 29.1), "rp2040_pcb": (64, 87.5, 26.6, 44.6, 29.1, 30.1),
        "rp2040_usbc": (82.7, 90.1, 31, 39.8, 30.1, 33.3), "oled": (20.74, 55.99, 26.3, 38.6, 37.6, 40.5),
        "xt30": (13.5, 23.8, 45.4, 50.6, top, 38.6), "xt30_plug": (13.5, 23.8, 45.4, 50.6, 38.6, 48.6),
        "tsop": (70.7, 76.7, 50.7, 56, top, 33.6), "sensor_headers": (28.5, 81.9, 21.6, 24, top, 35.1),
        "start_header": (16.7, 26.4, 21.6, 24, top, 35.1), "switch_body": (10.7, 23.7, 51, 57.7, top, 32.3),
        "switch_knob_travel": (14.2, 20.2, 57.7, 61.7, 28, 31), "hc06_header": (78.6, 88.7, 53, 55.4, top, 35.1),
        "key1": (60.68, 65.78, 50.73, 55.83, top, 28.1), "key3": (51.03, 56.13, 50.73, 55.83, top, 28.1),
        "servo_headers": (74.1, 86.8, 55.6, 58.1, top, 35.1),
    }.items():
        box(*b, "new", n)
        c.append({"command": "body.rename", "params": {"body": f"Body{len(c) // 2 + 1}", "name": n}})
    return c, None, []


PARTS = {"board_proxies": (board_proxies, "assembly_v22"), "top_deck": (top_deck, "top_cover_v22"), "electronics_cover": (cover, "top_cover_v22"),
         "main_chassis": (chassis, "chassis_v22"), "logo_backing": (logo_backing, "chassis_v22"),
         "charger_port": (charger_port, "chassis_v22"),
         "ballast_floor": (ballast_floor, "ballast_v22"), "ballast_block": (ballast_block, "ballast_v22"),
         "weight_shim": (weight_shim, "ballast_v22")}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        fn, folder = PARTS[name]
        cmds, base, extra = fn()
        out = SC / folder
        out.mkdir(exist_ok=True)
        (out / f"{name}.json").write_text(json.dumps(cmds, indent=1))
        args = CLI + ["run", str(out / f"{name}.json")] + (["--in", str(base)] if base else []) + extra
        args += ["--save", str(out / f"{name}.sc"), "--out", str(out / f"{name}.step"), "--out", str(out / f"{name}.stl")]
        r = subprocess.run(args, capture_output=True, text=True)
        print("==", name, r.returncode, (r.stdout + r.stderr)[-1500:])
        if r.returncode:
            sys.exit(r.returncode)
