"""Batches: python -m sumo.run checks | solo | bouts | pinned | sensitivity | matched [--n 80] [--jobs 8]
Writes results/<name>.json with every round and results/<name>.txt with the summary."""
import argparse
from collections import Counter
import json
import math
from multiprocessing import get_context
import time

from . import checks
from .firmware import SIM, build
from .match import FACINGS, OPPONENTS, play, solo
from .params import DRV_2S, POWER

FIXED = {"full ahead": (255, 255), "full reverse": (-255, -255), "spin 255": (-255, 255), "stop": (0, 0)}
VARIANTS = {
    "base": {}, "mu_tyre 0.5": {"mu_tyre": 0.5}, "mu_tyre 1.2": {"mu_tyre": 1.2}, "mu_blade 0.15": {"mu_blade": 0.15},
    "torsion 0.002": {"tyre_torsion": 0.002}, "torsion 0.010": {"tyre_torsion": 0.010},
    "range 0.25": {"opp_range": 0.25}, "range 0.60": {"opp_range": 0.60}, "range 0.90": {"opp_range": 0.90},
    "sensor 20 ms": {"opp_period": 0.020}, "loop 2 ms": {"loop_us": 2000}, "mass 0.45": {"mass": 0.45},
    "stall 0.4": {"stall_torque": 0.4 * 0.0980665}, "PWM 20 kHz": {"pwm_hz": 20000.0},
}


def wilson(k, n):
    """95 % interval of a share, %."""
    z, q = 1.96, k / n
    mid, half = q + z * z / (2 * n), z * math.sqrt(q * (1 - q) / n + z * z / (4 * n * n))
    return 100 * (mid - half) / (1 + z * z / n), 100 * (mid + half) / (1 + z * z / n)


def _call(job):
    label, fn, args, kw = job
    return label, fn(*args, **kw)._asdict()


def batch(name, jobs, n_jobs):
    build()  # once, before the workers start
    t = time.time()
    with get_context("spawn").Pool(n_jobs) as pool:
        rows = pool.map(_call, jobs, chunksize=2)
    groups = {}
    for label, r in rows:
        groups.setdefault(label, []).append(r)
    lines = [f"{name}: {len(rows)} rounds, {time.time() - t:.0f} s. MODEL ONLY, nothing is measured on the robot. [..] = 95 % interval",
             f"{'case':52}{'n':>5}{'win %':>17}{'loss %':>17}{'self-out %':>12}  outcomes"]
    for label, rs in groups.items():
        c, n = Counter(r["outcome"] for r in rs), len(rs)
        cell = []
        for kind in ("win", "loss"):
            k = sum(v for o, v in c.items() if o.startswith(kind))
            lo, hi = wilson(k, n)
            cell.append(f"{100 * k / n:5.0f} [{lo:3.0f}..{hi:3.0f}]")
        lines.append(f"{label:52}{n:5}{cell[0]:>17}{cell[1]:>17}{100 * c['loss_selfout'] / n:12.0f}  {dict(c.most_common())}")
    save(name, lines, rows)


def save(name, lines, data):
    out = SIM / "results"
    out.mkdir(exist_ok=True)
    (out / f"{name}.txt").write_text("\n".join(lines) + "\n")
    (out / f"{name}.json").write_text(json.dumps(data))
    print("\n".join(lines))


def run_checks():
    lines, data = ["Basic physics checks. MODEL ONLY, nothing is measured on the robot."], {}
    for name, p in POWER.items():
        r = {"top speed": {k: checks.top_speed(p, k) for k in (100, 125, 160, 200, 255)}, "spin 125 (deg at ms)": checks.spin(p, 125),
             "wall push N": checks.wall_push(p), "tilt": checks.max_tilt(p),
             "speed at the line, m/s: stayed on the ring, of 3": checks.edge_table(p)}
        data[name] = r
        lines += [f"\n{name}"] + [f"  {k}: {v}" for k, v in r.items()]
    save("checks", lines, data)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("what", choices=("checks", "solo", "bouts", "pinned", "sensitivity", "matched"))
    a.add_argument("--n", type=int, default=80)
    a.add_argument("--jobs", type=int, default=8)
    o = a.parse_args()
    seeds = range(o.n)
    if o.what == "checks":
        return run_checks()
    if o.what == "solo":
        jobs = [(f"{pw}, tactic {k + 1}, {s}", solo, (p, s, i, k), {"seconds": 10.0})
                for pw, p in POWER.items() if pw != "TA6586 2S" for k in range(4) for s in FACINGS for i in seeds]
    elif o.what == "bouts":
        jobs = [(f"{pw}, {opp}, {s}", play, (p, opp, s, i), {}) for pw, p in POWER.items() for opp in OPPONENTS for s in ("face", "side", "back") for i in seeds]
    elif o.what == "pinned":
        jobs = [(f"{pw}, pinned, firmware", play, (p, "rammer", "pinned", i), {}) for pw, p in POWER.items() for i in seeds]
        jobs += [(f"DRV8874 2S, pinned, {f}", play, (DRV_2S, "rammer", "pinned", i), {"fixed": c}) for f, c in FIXED.items() for i in seeds]
    elif o.what == "matched":  # the operator picks the tactic after looking at the start position
        jobs = [(f"{pw}, {opp}, {s}, tactic {k + 1}", play, (p, opp, s, i, k), {}) for pw, p in POWER.items() if pw != "TA6586 2S"
                for opp in ("rammer", "flanker") for s, k in (("opp_left", 0), ("opp_left", 2), ("opp_right", 0), ("opp_right", 3), ("back", 1))
                for i in seeds]
    else:
        jobs = [(f"{v}, {opp} {s}", play, (DRV_2S.with_(**kw), opp, s, i), {}) for v, kw in VARIANTS.items()
                for opp, s in (("flanker", "face"), ("flanker", "side"), ("rammer", "pinned"), ("stationary", "face")) for i in seeds]
    batch(o.what, jobs, o.jobs)


if __name__ == "__main__":
    main()
