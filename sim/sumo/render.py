"""Frame sheet or mp4 of one round: python -m sumo.render flanker side 3 [--power "DRV8874 3S"] [--tactic 0]"""
import argparse
import os
import subprocess

os.environ.setdefault("MUJOCO_GL", "egl")
import mujoco

from .firmware import SIM
from .match import OPPONENTS, play
from .params import POWER


def main():
    a = argparse.ArgumentParser()
    a.add_argument("opponent", choices=OPPONENTS)
    a.add_argument("start")
    a.add_argument("seed", type=int)
    a.add_argument("--power", default="DRV8874 2S", choices=POWER)
    a.add_argument("--tactic", type=int, default=0)
    a.add_argument("--fps", type=int, default=30)
    o = a.parse_args()
    path = SIM / "out" / f"{o.opponent}_{o.start}_{o.seed}_{o.power.replace(' ', '_')}_t{o.tactic}.mp4"
    path.parent.mkdir(exist_ok=True)
    cam = mujoco.MjvCamera()
    cam.lookat[:], cam.distance, cam.elevation, cam.azimuth = (0, 0, 0), 1.15, -60, 90
    opt = mujoco.MjvOption()
    opt.geomgroup[3] = 1  # ring and floor
    st = {"next": 0.0, "r": None}
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x720", "-r", str(o.fps),
                           "-i", "-", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)

    def frame(w, t, state):
        if t >= st["next"]:
            st["next"] += 1 / o.fps
            st["r"] = st["r"] or mujoco.Renderer(w.model, 720, 960)
            st["r"].update_scene(w.data, cam, opt)
            ff.stdin.write(st["r"].render().tobytes())

    print(play(POWER[o.power], o.opponent, o.start, o.seed, o.tactic, frame))
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    print(path)


if __name__ == "__main__":
    main()
