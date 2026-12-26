"""One round: robot 0 runs the real firmware, robot 1 is scripted and has the same body and motors."""
import math
import random
from typing import NamedTuple

from .firmware import Firmware
from .params import Params
from .world import World

FACINGS = {"face": (0,), "side": (-90, 90), "back": (180,)}
OPP_ON = {"opp_left": (-90,), "opp_right": (90,)}  # "side" split by where the operator sees the opponent
OPPONENTS = ("stationary", "circling", "rammer", "flanker")
ROUND_S, IDLE_S, MOTIONLESS_S = 90.0, 10.0, 5.0  # [RULES]
MOVED_M, MOVED_RAD, DISPLACED_M = 0.005, math.radians(5), 0.02  # [ASSUMED] judge's eye


class Result(NamedTuple):
    outcome: str  # win_* / loss_* / draw_* / replay_*
    time: float
    side_share: float  # share of the contact time with the opponent on our side or rear


def at_edge(p: Params, a, yaw, inside):
    """Pose at polar angle `a` with the outermost corner `inside` m from the ring edge."""
    c, s = math.cos(yaw - a), math.sin(yaw - a)
    lim = p.ring_radius - inside
    r = min(math.sqrt(lim ** 2 - (s * x + c * y) ** 2) - (c * x - s * y)
            for x in (-p.half_length, p.half_length) for y in (-p.half_width, p.half_width))
    return r * math.cos(a), r * math.sin(a), yaw


def bearing(pose, x, y):
    return math.remainder(math.atan2(y - pose[1], x - pose[0]) - pose[2], math.tau)


class Scripted:
    """Knows our true pose, refreshed at 30 Hz with +-5 deg error: harsher than a robot with real sensors."""

    def __init__(self, kind, rng, speed=200):
        self.kind, self.rng, self.speed = kind, rng, speed
        self.turn = rng.choice((-1, 1))
        self.side = 0
        self.escape_at, self.next_look, self.cmd = -1.0, 0.0, (0, 0)

    def __call__(self, w: World, t):
        if self.kind == "stationary":
            return 0, 0
        x, y, _ = pose = w.pose(1)
        # leave the edge when the nose reaches the white line and we are not in front of it
        nose = math.hypot(*w.point(1, w.p.line_pos[0], 0))
        ours = w.pose(0)
        gap = math.hypot(ours[0] - x, ours[1] - y)
        if nose > w.p.ring_radius - w.p.border and not (gap < 0.13 and abs(bearing(pose, *ours[:2])) < 0.6):
            self.escape_at = t
        if t - self.escape_at < 0.2:
            return -160, -160
        if t - self.escape_at < 0.4:
            return 125 * self.turn, -125 * self.turn
        if self.kind == "circling":
            return (140, 90) if self.turn > 0 else (90, 140)
        if t >= self.next_look:
            self.next_look = t + 0.033
            self.cmd = self._chase(pose, ours)
        return self.cmd

    def _chase(self, pose, ours):
        tx, ty = ours[:2]
        if self.kind == "flanker":
            seen_from_us = bearing(ours, *pose[:2])
            if not math.radians(60) <= abs(seen_from_us) <= math.radians(120):
                # go to a point 0.17 m beside us, then turn in
                if self.side == 0 or abs(seen_from_us) > math.radians(20):
                    self.side = 1 if seen_from_us > 0 else -1
                a = ours[2] + self.side * math.pi / 2
                px, py = tx + 0.17 * math.cos(a), ty + 0.17 * math.sin(a)
                if math.hypot(px, py) < 0.33:
                    tx, ty = px, py
        err = bearing(pose, tx, ty) + self.rng.uniform(-0.09, 0.09)
        if abs(err) > math.radians(35):
            s = 125 if err > 0 else -125
            return -s, s
        return self.speed - 150 * err, self.speed + 150 * err


class Referee:
    def __init__(self, poses, must_push=False):
        self.must_push = must_push  # no point for a motionless opponent: a parked dummy has to be found and pushed out
        self.last_contact = 0.0
        self.still = [(q, 0.0) for q in poses]  # neither moved nor turned since
        self.stuck = list(self.still)           # not displaced since

    def update(self, t, poses, touch, out):
        if touch:
            self.last_contact = t
        recent = touch or (self.last_contact and t - self.last_contact < 0.5)
        if all(out):
            return "draw_both_out"
        if out[1]:
            return "win_push" if recent else "win_selfout"
        if out[0]:
            return "loss_pushed" if recent else "loss_selfout"
        for i, (x, y, yaw) in enumerate(poses):
            (ax, ay, ayaw), _ = self.still[i]
            if math.hypot(x - ax, y - ay) > MOVED_M or abs(math.remainder(yaw - ayaw, math.tau)) > MOVED_RAD:
                self.still[i] = ((x, y, yaw), t)
            (ax, ay, _), _ = self.stuck[i]
            if math.hypot(x - ax, y - ay) > DISPLACED_M:
                self.stuck[i] = ((x, y, yaw), t)
        idle = [t - since for _, since in self.still]
        if idle[1] >= MOTIONLESS_S and idle[0] < 1 and not self.must_push:
            return "win_motionless"
        if idle[0] >= MOTIONLESS_S and idle[1] < 1:
            return "loss_motionless"
        if t - self.last_contact >= IDLE_S:
            return "replay_no_contact"
        if all(t - since >= IDLE_S for _, since in self.stuck):
            return "replay_interlock"
        return "draw_timeout" if t >= ROUND_S else None


def play(p: Params, opponent, start, seed, tactic=0, frame=None, fixed=None):
    """start: "face", "side", "back", "opp_left", "opp_right" (how our robot stands at the ring edge, +-15 deg), or "pinned": ring centre,
    the opponent already touches our side at 60..120 deg and pushes.
    fixed: constant (left, right) PWM instead of the firmware, to see what is possible at all."""
    rng = random.Random(f"{opponent}/{start}/{seed}")
    w = World(p)
    if start == "pinned":
        yaw, side = rng.uniform(-math.pi, math.pi), rng.choice((-1, 1))
        w.place(0, 0, 0, yaw)
        hx, hy = w.point(0, rng.uniform(-0.03, 0.03), side * p.half_width)
        yaw1 = yaw - side * math.pi / 2 + math.radians(rng.uniform(-30, 30))
        reach = 0.001 + p.half_length + p.half_width * abs(math.sin(yaw1 - yaw + side * math.pi / 2))
        w.place(1, hx - reach * math.cos(yaw1), hy - reach * math.sin(yaw1), yaw1)
    else:
        for i, centre in enumerate((math.pi, 0.0)):
            a = centre + math.radians(rng.uniform(-30, 30))
            turn = rng.choice((FACINGS | OPP_ON)[start]) if i == 0 else 0
            w.place(i, *at_edge(p, a, a + math.pi + math.radians(turn + rng.uniform(-15, 15)), rng.uniform(0.001, 0.015)))
    w.step(0.05)
    w.step(rng.randrange(20) / 1000)  # random phase of the 20 ms PWM period
    fw, them = Firmware(tactic, p.loop_us), Scripted(opponent, rng)
    t0, ref = w.t, Referee([w.pose(0), w.pose(1)], opponent == "stationary")
    side_ms = touch_ms = 0
    while True:
        t = w.t - t0
        left, right, state = fw.run(1000, w.sensors(0))
        w.drive(0, *(fixed or (left, right)))
        w.drive(1, *them(w, t))
        w.step(0.001)
        poses, (touch, out) = [w.pose(0), w.pose(1)], w.contacts()
        if touch:
            touch_ms += 1
            side_ms += abs(bearing(poses[0], *poses[1][:2])) > math.radians(45)
        if frame:
            frame(w, t, state)
        outcome = ref.update(t, poses, touch, out)
        if outcome:
            return Result(outcome, round(t, 3), side_ms / max(1, touch_ms))


def solo(p: Params, start, seed, tactic=0, seconds=20.0):
    """Alone on the ring: "loss_selfout" or "stayed"."""
    rng = random.Random(f"solo/{start}/{seed}")
    w = World(p, 1)
    a = rng.uniform(-math.pi, math.pi)
    w.place(0, *at_edge(p, a, a + math.pi + math.radians(rng.choice(FACINGS[start]) + rng.uniform(-15, 15)), rng.uniform(0.001, 0.015)))
    w.step(0.05 + rng.randrange(20) / 1000)
    fw, t0 = Firmware(tactic, p.loop_us), w.t
    while w.t - t0 < seconds:
        left, right, _ = fw.run(1000, w.sensors(0))
        w.drive(0, left, right)
        w.step(0.001)
        if w.contacts()[1][0]:
            return Result("loss_selfout", round(w.t - t0, 3), 0.0)
    return Result("stayed", seconds, 0.0)
