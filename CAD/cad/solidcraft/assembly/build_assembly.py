#!/usr/bin/env python3
"""Generate the Joltik V2 native SolidCraft assembly from the 13 rebuilt parts.

Places all 18 custom-part instances (8 single + 5 paired) in the exact poses
measured from `CAD/Joltik2.0 Assembly.sc`, shifted so that `base_plate`
bounding-box minimum sits at (0, 0, 0).

Run from `CAD/cad/solidcraft/assembly/`:
    python3 build_assembly.py
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "joltik_v2_assembly.json"
OUT_SC = HERE / "joltik_v2_assembly.sc"

# Exact assembly frame shift: base_plate bbox min in `CAD/Joltik2.0 Assembly.sc`.
SOURCE_ORIGIN_MM = (621.1123884806129, -1313.9024916483008, 856.9585297210882)


def mat3x4(R: list[list[float]], t: list[float]) -> list[float]:
    return [
        R[0][0], R[0][1], R[0][2], t[0],
        R[1][0], R[1][1], R[1][2], t[1],
        R[2][0], R[2][1], R[2][2], t[2],
    ]


def rot_x(deg: float) -> list[list[float]]:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]]


def matmul3(A: list[list[float]], B: list[list[float]]) -> list[list[float]]:
    return [
        [sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)]
        for i in range(3)
    ]


I3 = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]

# Wheel disc R rotation matched to `NONE` in `Joltik2.0 Assembly.sc` via COM & inspect.compare.
WHEEL_R_BASE = [[0.0, 0.0, -1.0], [0.0, -1.0, 0.0], [-1.0, 0.0, 0.0]]
WHEEL_R_ANGLE_DEG = -14.861419822905056
WHEEL_R_ROT = matmul3(rot_x(WHEEL_R_ANGLE_DEG), WHEEL_R_BASE)

# Exact 60 deg tilt for `joltik_logo` onto the 60 deg front slope.
LOGO_ROT = rot_x(60.0)

# Axle center (Y, Z) shared by wheel_disc and tire pairs.
AXLE_Y = 72.04455750125385
AXLE_Z = 9.0

# Order matters: `base_plate` is inserted first so SolidCraft grounds it automatically.
PLACEMENTS: list[dict] = [
    # Single grounded base
    {
        "name": "base_plate",
        "part": "base_plate",
        "reuse": False,
        "R": I3,
        "t": [49.0, 43.664109102788004, 0.0],
    },
    # Chassis & sheet-metal plates
    {
        "name": "main_chassis",
        "part": "main_chassis",
        "reuse": False,
        "R": I3,
        "t": [1.0, 0.8660254037844386, 3.0],
    },
    {
        "name": "top_plate",
        "part": "top_plate",
        "reuse": False,
        "R": I3,
        "t": [0.9999999900564163, 14.734869923926553, 26.99281872732297],
    },
    {
        "name": "front_plate",
        "part": "front_plate",
        "reuse": False,
        "R": I3,
        "t": [0.0, -2.633974596217863, -3.0621778264945014],
    },
    {
        "name": "side_panel",
        "part": "side_panel",
        "reuse": False,
        "R": [[0.0, 0.0, 1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
        "t": [0.0, 0.8618792940723168, 2.9928187273229003],
    },
    {
        "name": "side_panel_R",
        "part": "side_panel",
        "reuse": True,
        "R": [[0.0, 0.0, 1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
        "t": [97.0, 0.8618792940723168, 2.9928187273229003],
    },
    # Internal ballast (×2)
    {
        "name": "weight_boost",
        "part": "weight_boost",
        "reuse": False,
        "R": [[-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, -1.0]],
        "t": [16.75, 37.75844444369343, 14.87881872732271],
    },
    {
        "name": "weight_boost_R",
        "part": "weight_boost",
        "reuse": True,
        "R": I3,
        "t": [81.25, 37.75844444364727, 4.878818727323051],
    },
    # Motor brackets (×2)
    {
        "name": "motor_bracket",
        "part": "motor_bracket",
        "reuse": False,
        "R": I3,
        "t": [24.0, 56.76089660484369, 3.0],
    },
    {
        "name": "motor_bracket_R",
        "part": "motor_bracket",
        "reuse": True,
        "R": I3,
        "t": [54.0, 56.76089660484369, 3.0],
    },
    # Wheels & tires (×2 each)
    {
        "name": "wheel_disc",
        "part": "wheel_disc",
        "reuse": False,
        "R": [[0.0, 0.0, 1.0], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0]],
        "t": [0.0, AXLE_Y, AXLE_Z],
    },
    {
        "name": "wheel_disc_R",
        "part": "wheel_disc",
        "reuse": True,
        "R": WHEEL_R_ROT,
        "t": [98.0, AXLE_Y, AXLE_Z],
    },
    {
        "name": "tire",
        "part": "tire",
        "reuse": False,
        "R": [[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]],
        "t": [1.5, AXLE_Y, AXLE_Z],
    },
    {
        "name": "tire_R",
        "part": "tire",
        "reuse": True,
        "R": [[0.0, 0.0, -1.0], [-1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
        "t": [96.5, AXLE_Y, AXLE_Z],
    },
    # Front badge & backing
    {
        "name": "joltik_logo",
        "part": "joltik_logo",
        "reuse": False,
        "R": LOGO_ROT,
        "t": [0.0, 11.677922165202531, 23.72675451696473],
    },
    {
        "name": "logo_backing",
        "part": "logo_backing",
        "reuse": False,
        "R": I3,
        "t": [5.0, 15.295636023816165, 27.992818727322422],
    },
    # Rear electronics mounts
    {
        "name": "servo_mount",
        "part": "servo_mount",
        "reuse": False,
        "R": I3,
        "t": [25.10286512440961, 61.94480326117745, 27.99281872732297],
    },
    {
        "name": "charger_port",
        "part": "charger_port",
        "reuse": False,
        "R": I3,
        "t": [20.5, 56.30066995619737, 17.992818632659986],
    },
]


PLASTIC_COMPONENTS = [
    "main_chassis",
    "motor_bracket",
    "servo_mount",
    "charger_port",
    "joltik_logo",
]


def build_commands() -> list[dict]:
    cmds: list[dict] = []
    for p in PLACEMENTS:
        params: dict = {
            "path": f"../{p['part']}/{p['part']}.sc",
            "matrix": mat3x4(p["R"], p["t"]),
        }
        if p["reuse"]:
            params["reuse"] = True
        else:
            params["name"] = p["name"]
        cmds.append({"command": "component.insert_design", "params": params})
    cmds.append(
        {
            "command": "appearance.assign",
            "params": {
                "components": PLASTIC_COMPONENTS,
                "appearance": "ABS - Yellow",
            },
        }
    )
    return cmds


def main() -> None:
    cmds = build_commands()
    OUT_JSON.write_text(json.dumps(cmds, indent=2) + "\n", encoding="utf-8")
    proc = subprocess.run(
        [
            "solidcraft-cli",
            "run",
            str(OUT_JSON),
            "--save",
            str(OUT_SC),
            "--results",
        ],
        cwd=str(HERE),
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr)
        raise SystemExit(proc.returncode)
    results = json.loads(proc.stdout)
    print(f"Built {OUT_SC} with {len(results)} occurrences.")
    for p, r in zip(PLACEMENTS, results):
        print(f"  {p['name']:16s} -> comp={r.get('component')} occ={r.get('occurrence')} warnings={r.get('warnings', [])}")


if __name__ == "__main__":
    main()
