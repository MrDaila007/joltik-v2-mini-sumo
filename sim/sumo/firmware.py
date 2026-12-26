"""The real Zephyr combat code compiled for the PC (fw/harness.c). One Firmware per process: the C code has
static state."""
import ctypes
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

SIM = Path(__file__).resolve().parents[1]
SRC = SIM.parent / "FIRMWARE/joltik_v2_zephyr/src"
FL, FR, C, L, R, LINE_L, LINE_R = (1 << i for i in range(7))
ON_RING = LINE_L | LINE_R
STATES = ("waiting", "searching", "attacking", "backoff", "tactic", "countdown")


def cut(text, start, end):
    """The one piece of `text` from marker `start` up to marker `end`; fails loudly if the firmware moved on."""
    if text.count(start) != 1:
        raise ValueError(f"marker not found exactly once: {start!r}")
    a = text.index(start)
    return text[a:text.index(end, a)]


def build(src=SRC):
    includes = {
        "settings.inc": cut((src / "settings.c").read_text(), "struct robot_settings g_settings = {", "};") + "};\n",
        "main_loop.inc": cut((src / "main.c").read_text(), "/* Check line sensors (always active) */", "\n\t}\n\n\treturn 0;"),
    }
    inputs = [*sorted((SIM / "fw").rglob("*.[ch]")), *(src / f for f in ("combat.c", "tactics.c")), *sorted(src.glob("*.h"))]
    key = hashlib.sha256("".join([*includes.values(), *(f.read_text() for f in inputs)]).encode()).hexdigest()[:16]
    lib = SIM / "out" / f"fw_{key}.so"
    if not lib.exists():
        lib.parent.mkdir(exist_ok=True)
        tmp = Path(tempfile.mkdtemp(dir=lib.parent, prefix="build_"))
        for name, text in includes.items():
            (tmp / name).write_text(text)
        subprocess.run(["gcc", "-shared", "-fPIC", "-O1", "-Wall", "-Werror", f"-I{tmp}", f"-I{SIM / 'fw/include'}",
                        f"-I{src}", str(SIM / "fw/harness.c"), "-o", str(tmp / "fw.so")], check=True)
        os.replace(tmp / "fw.so", lib)
    return lib


class Firmware:
    def __init__(self, tactic=0, loop_us=100, src=SRC):
        self.lib = ctypes.CDLL(str(build(src)))
        self.motors = (ctypes.c_int * 2)()
        self.lib.fw_reset(tactic, loop_us)

    def run(self, us, sensors):
        """Returns (left, right, state): PWM -255..255 (drive() clamps at 255 on the robot)."""
        state = self.lib.fw_run(us, sensors, self.motors)
        return self.motors[0], self.motors[1], STATES[state]
