#!/usr/bin/env python3
"""Joltik 2.2 assembly: the 2026-12-20 placements, v22 parts swapped in, board STEP placed."""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SC = HERE.parent
sys.path[:0] = [str(SC / "assembly"), str(SC / "top_cover_v22")]
from build_assembly import PLACEMENTS, PLASTIC_COMPONENTS, mat3x4, I3  # noqa: E402
from build_v22 import CLI  # noqa: E402

BOARD = HERE.parents[3] / "PCB/.work/cadv22/DRV8874.step"
SWAP = {"main_chassis": "chassis_v22/main_chassis", "logo_backing": "chassis_v22/logo_backing",
        "charger_port": "chassis_v22/charger_port", "top_plate": "top_cover_v22/top_deck"}
cmds = []
for p in PLACEMENTS:
    name, t = p["name"], list(p["t"])
    if name == "servo_mount":
        t[2] += 1.0  # deck is 2 mm, the steel plate was 1 mm
    path = SWAP.get(name, f"{p['part']}/{p['part']}")
    params = {"path": f"../{path}.sc", "matrix": mat3x4(p["R"], t)}
    params.update({"reuse": True} if p["reuse"] else {"name": "top_deck" if name == "top_plate" else name})
    cmds.append({"command": "component.insert_design", "params": params})
for name, path in (("electronics_cover", "../top_cover_v22/electronics_cover.sc"), ("board_proxies", "board_proxies.sc")):
    cmds.append({"command": "component.insert_design", "params": {"path": path, "name": name, "matrix": mat3x4(I3, [0, 0, 0])}})
cmds.append({"command": "file.insert_step", "params": {"path": str(BOARD), "name": "pcb_drv8874", "link": False,
             "flatten": True, "matrix": mat3x4([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], [195.11, -61.973, 24.993])}})
# ballast: parts are built in the robot frame; shims copy the weight boost poses, 4 mm (its thickness -> 10) higher
for name in ("ballast_floor", "ballast_block"):
    cmds.append({"command": "component.insert_design", "params": {"path": f"../ballast_v22/{name}.sc", "name": name, "matrix": mat3x4(I3, [0, 0, 0])}})
for p in PLACEMENTS:
    if p["part"] == "weight_boost":
        flipped = p["R"][2][2] < 0
        t = [p["t"][0], p["t"][1], p["t"][2] + (4.0 if flipped else 10.0)]
        params = {"path": "../ballast_v22/weight_shim.sc", "matrix": mat3x4(p["R"], t)}
        params.update({"reuse": True} if p["reuse"] else {"name": "weight_shim"})
        cmds.append({"command": "component.insert_design", "params": params})
cmds.append({"command": "file.insert_step", "params": {"path": str(HERE / "front_sensors.step"), "name": "front_sensors", "link": False, "flatten": True}})
cmds.append({"command": "appearance.assign", "params": {"components": PLASTIC_COMPONENTS + ["logo_backing", "top_deck", "electronics_cover"], "appearance": "ABS - Yellow"}})
(HERE / "joltik_v22_assembly.json").write_text(json.dumps(cmds, indent=1))
r = subprocess.run(CLI + ["run", str(HERE / "joltik_v22_assembly.json"), "--save", str(HERE / "joltik_v22_assembly.sc")] + sys.argv[1:], cwd=HERE, capture_output=True, text=True)
print(r.returncode, (r.stdout + r.stderr)[-2500:])
sys.exit(r.returncode)
