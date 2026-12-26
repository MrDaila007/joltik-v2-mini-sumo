"""Basic physics scenarios on one robot. Plain numbers, no pass marks: there is no measurement to compare with yet."""
import math

import mujoco
import numpy as np

from .firmware import ON_RING
from .params import Params
from .world import World


def _open_floor(p, **kw):
    w = World(p.with_(ring_radius=3.0, barrier_gap=1.0), 1, **kw)
    w.place(0, 0, 0, 0)
    w.step(0.1)
    return w


def top_speed(p: Params, pwm=255):
    w = _open_floor(p)
    w.drive(0, pwm, pwm)
    v = []
    for _ in range(1500):
        w.step()
        v.append(w.forward_speed(0))
    top = float(np.mean(v[-200:]))
    return {"v": top, "t90_ms": next(k for k, s in enumerate(v) if s >= 0.9 * top) + 1}


def spin(p: Params, pwm):
    """Degrees turned in 100 / 200 / 400 ms from rest."""
    w = _open_floor(p)
    w.drive(0, -pwm, pwm)
    total, last, out = 0.0, 0.0, {}
    for ms in range(1, 401):
        w.step()
        yaw = w.pose(0)[2]
        total, last = total + math.remainder(yaw - last, math.tau), yaw
        if ms in (100, 200, 400):
            out[ms] = math.degrees(total)
    return out


def wall_push(p: Params):
    """Mean force on a fixed wall at full PWM, N."""
    w = _open_floor(p, wall_x=0.06)
    wall, f, forces = w.model.geom("wall").id, np.zeros(6), []
    w.drive(0, 255, 255)
    for ms in range(800):
        w.step()
        if ms < 400:
            continue
        total = 0.0
        for j, c in enumerate(w.data.contact):
            if wall in (c.geom1, c.geom2):
                mujoco.mj_contactForce(w.model, w.data, j, f)
                total += abs(f[:3] @ c.frame.reshape(3, 3)[:, 0])
        forces.append(total)
    return float(np.mean(forces))


def edge_stop(p: Params, start_x, phase_ms=0, pwm=200):
    """Run at the edge from start_x, answer the first white reading like backoff(): reverse at 160.
    (speed at the white line, stayed on the ring)."""
    w = World(p, 1)
    w.place(0, start_x, 0, 0)
    w.step(0.1 + phase_ms / 1000)
    w.drive(0, pwm, pwm)
    speed = seen = None
    while w.t < 4:
        w.step()
        if seen is None and w.sensors(0) & ON_RING != ON_RING:
            seen, speed = w.t, w.forward_speed(0)
            w.drive(0, -160, -160)
        if w.contacts()[1][0]:
            return speed, False
        if seen is not None and w.t > seen + 0.25:
            return speed, True
    raise RuntimeError("never reached the white line")


def edge_table(p: Params):
    """{mean speed at the line, m/s: rounds that stayed on the ring, of 3 PWM phases}"""
    out = {}
    for x in (0.29, 0.27, 0.25, 0.22, 0.15, 0.0):
        r = [edge_stop(p, x, ph) for ph in (0, 7, 14)]
        out[round(sum(v for v, _ in r) / 3, 2)] = sum(ok for _, ok in r)
    return out


def max_tilt(p: Params):
    """Largest pitch (deg) and whether it flips: full ahead, full reverse, full ahead, spin."""
    w = _open_floor(p)
    worst, up = 0.0, 1.0
    for left, right in ((255, 255), (-255, -255), (255, 255), (-255, 255)):
        w.drive(0, left, right)
        for _ in range(500):
            w.step()
            worst, up = max(worst, abs(w.pitch(0))), min(up, w.up(0))
    return {"pitch": worst, "flipped": up < 0.3}
