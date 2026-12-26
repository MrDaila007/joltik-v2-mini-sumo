"""MuJoCo ring with one or two copies of our robot body, its sensors and its motor drive.
Collision bits: 1 ring, floor and barrier; 2 robot a; 4 robot b; 8 ground seen by the front skids only."""
import math

import mujoco
import numpy as np

from .firmware import FL, FR, L, LINE_L, LINE_R, R
from .params import Params

SOLID = 'solref="0.004 1" solimp="0.95 0.99 0.0005"'
BITS = (FL, FR, L, R)


def _f(*v):
    return " ".join(f"{x:.6g}" for x in v)


def _robot(n, p: Params):
    bit, other, group, color = (2, 4, 1, "0.95 0.8 0.1 1") if n == "a" else (4, 2, 2, "0.2 0.45 0.9 1")
    hit = f'group="{group}" contype="{bit}" conaffinity="{1 | other}" {SOLID}'
    body = f'{hit} friction="{p.mu_body} 0.005 0.0001" mass="0"'
    rear, front, w = -p.half_length, p.blade_top[0], p.half_width
    parts = [
        f'<geom name="{n}_hull" type="box" pos="{_f((rear + front) / 2, 0, (p.floor_z + p.top_z) / 2)}" '
        f'size="{_f((front - rear) / 2, w, (p.top_z - p.floor_z) / 2)}" {body} rgba="{color}"/>',
        f'<geom name="{n}_blade" type="mesh" mesh="blade" {body} rgba="0.7 0.7 0.75 1"/>',
    ]
    for s, y in (("l", w - 0.003), ("r", 0.003 - w)):  # the edge rests on its two corners
        parts.append(f'<geom name="{n}_skid{s}" type="sphere" size="0.001" pos="{_f(p.blade_tip[0] - 0.001, y, p.blade_tip[1] + 0.001)}" '
                     f'group="{group}" contype="0" conaffinity="8" friction="{p.mu_blade} 0.0001 0.0001" priority="1" {SOLID} mass="0"/>')
    for s, y in (("l", p.wheel_y), ("r", -p.wheel_y)):
        parts.append(
            f'<body pos="{_f(p.axle_x, y, p.wheel_radius)}"><joint name="{n}_j{s}" type="hinge" axis="0 1 0" armature="{p.rotor_inertia}" frictionloss="{p.friction_torque:.6g}"/>'
            f'<geom name="{n}_tyre{s}" type="ellipsoid" size="{_f(p.wheel_radius, p.wheel_half_width, p.wheel_radius)}" mass="{p.wheel_mass}" '
            f'condim="4" friction="{p.mu_tyre} {p.tyre_torsion} 0.0001" priority="1" {hit} rgba="0.15 0.15 0.15 1"/></body>')
    m = p.mass - 2 * p.wheel_mass
    cx = (p.mass * p.com[0] - 2 * p.wheel_mass * p.axle_x) / m
    cz = (p.mass * p.com[2] - 2 * p.wheel_mass * p.wheel_radius) / m
    a, b, c = p.inertia_box
    inertia = (m * (b * b + c * c) / 12, m * (a * a + c * c) / 12, m * (a * a + b * b) / 12)
    return (f'<body name="{n}"><freejoint name="{n}_free"/><inertial pos="{_f(cx, p.com[1], cz)}" mass="{m:.6g}" '
            f'diaginertia="{_f(*inertia)}"/>{"".join(parts)}</body>')


def mjcf(p: Params, robots=2, wall_x=None):
    r, h, w = p.ring_radius, p.ring_height, p.half_width
    ground = f'group="3" contype="9" conaffinity="6" friction="{p.mu_body} 0.005 0.0001" {SOLID}'
    (tx, tz), (bx, bz) = p.blade_tip, p.blade_top
    # solid behind the 1 mm plate (a thin one is tunnelled through); 0.3 mm higher, so on flat ground the skids carry
    blade = " ".join(_f(x, s * w, z + 0.0003) for x, z in ((tx, tz), (bx, bz), (bx, tz)) for s in (-1, 1))
    b, bh = r + p.barrier_gap, p.barrier_height
    geoms = [f'<geom name="ring" type="cylinder" size="{_f(r, h / 2)}" pos="0 0 {-h / 2}" rgba="0.95 0.95 0.95 1" {ground}/>',
             f'<geom type="cylinder" size="{_f(r - p.border, 0.00005)}" group="3" contype="0" conaffinity="0" rgba="0.05 0.05 0.05 1"/>',
             f'<geom name="floor" type="plane" size="3 3 0.1" pos="0 0 {-h}" rgba="0.45 0.4 0.35 1" {ground}/>']
    for x, y, sx, sy in ((b, 0, .005, b), (-b, 0, .005, b), (0, b, b, .005), (0, -b, b, .005)):
        geoms.append(f'<geom type="box" pos="{_f(x, y, bh / 2 - h)}" size="{_f(sx, sy, bh / 2)}" group="0" contype="1" conaffinity="6" '
                     'rgba="0.6 0.6 0.6 0.3"/>')
    if wall_x is not None:
        geoms.append(f'<geom name="wall" type="box" pos="{_f(wall_x + 0.02, 0, 0.05)}" size="0.02 0.2 0.05" group="0" contype="1" '
                     f'conaffinity="6" friction="{p.mu_body} 0.005 0.0001" {SOLID}/>')
    names = "ab"[:robots]
    motors = "".join(f'<general joint="{n}_j{s}" biastype="affine" forcelimited="true" forcerange="-1 1"/>' for n in names for s in "lr")
    return (f'<mujoco><option timestep="{p.dt}" integrator="implicitfast" cone="elliptic" impratio="5"/>'
            '<visual><global offwidth="960" offheight="720"/><headlight ambient="0.5 0.5 0.5"/></visual>'
            f'<asset><mesh name="blade" vertex="{blade}"/></asset><worldbody><light pos="0.4 -0.4 2" dir="-0.2 0.2 -1"/>'
            f'{"".join(geoms)}{"".join(_robot(n, p) for n in names)}</worldbody><actuator>{motors}</actuator></mujoco>')


def pwm_state(level, reverse, f0, f1):
    """Share of the slice [f0, f1] of one PWM period in which the PWM pin is high -> (drive share, drive sign, off = brake).
    Forward: high drives, low coasts. Reverse (other input high): low drives, high brakes. motors.c motor_pulse()."""
    high = max(0.0, min(level, f1) - f0) / (f1 - f0)
    return (1 - high, -1, True) if reverse else (high, 1, False)


class World:
    def __init__(self, p: Params, robots=2, wall_x=None):
        self.p, self.n = p, robots
        self.model = m = mujoco.MjModel.from_xml_string(mjcf(p, robots, wall_x))
        self.data = mujoco.MjData(m)
        names = "ab"[:robots]
        self.body = [m.body(n).id for n in names]
        self._q = [m.joint(f"{n}_free").qposadr[0] for n in names]
        self._v = [m.joint(f"{n}_free").dofadr[0] for n in names]
        self._group = m.geom_group.copy()
        self._ring, self._floor = m.geom("ring").id, m.geom("floor").id
        self._level, self._cmd, self._rev = [0.0] * 2 * robots, [0.0] * 2 * robots, [False] * 2 * robots
        self._set = [None] * 2 * robots
        self._period = -1
        h = math.radians(p.opp_half_angle)
        self._rays = [np.array([(math.cos(math.radians(yaw) + d), math.sin(math.radians(yaw) + d), 0) for d in (-h, 0, h)])
                      for _, _, yaw in p.opp_sensors]
        self._seen = [[0, 0] for _ in names]  # [output now, next output]
        self._next = [0.0] * robots
        mujoco.mj_forward(m, self.data)

    @property
    def t(self):
        return self.data.time

    def place(self, i, x, y, yaw):
        a = self._q[i]
        self.data.qpos[a:a + 7] = (x, y, 0.0003, math.cos(yaw / 2), 0, 0, math.sin(yaw / 2))
        mujoco.mj_forward(self.model, self.data)

    def pose(self, i):
        m = self.data.xmat[self.body[i]]
        x, y, _ = self.data.xpos[self.body[i]]
        return float(x), float(y), math.atan2(m[3], m[0])

    def up(self, i):
        return float(self.data.xmat[self.body[i]][8])

    def pitch(self, i):
        return math.degrees(math.asin(max(-1, min(1, self.data.xmat[self.body[i]][6]))))

    def forward_speed(self, i):
        v, m = self.data.qvel[self._v[i]:self._v[i] + 2], self.data.xmat[self.body[i]]
        return float(v[0] * m[0] + v[1] * m[3])

    def point(self, i, x, y):
        px, py, yaw = self.pose(i)
        c, s = math.cos(yaw), math.sin(yaw)
        return px + c * x - s * y, py + s * x + c * y

    # --- motors ---
    def drive(self, i, left, right):
        """drive() of motors.c: the direction pin changes at once, the PWM level when the period wraps."""
        for k, v in enumerate((left, right)):
            v = max(-255, min(255, v))
            self._rev[2 * i + k] = v < 0
            self._cmd[2 * i + k] = (255 + v if v < 0 else v) / 255

    def _motors(self):
        p, m = self.p, self.model
        pos = self.t * p.pwm_hz + 1e-9
        period, width = int(pos), p.dt * p.pwm_hz
        if period != self._period:
            self._period, self._level = period, list(self._cmd)
        k_t = p.stall_torque / p.stall_current
        for j, level in enumerate(self._level):
            slice_ = (pos - period, pos - period + width) if width < 1 else (0.0, 1.0)
            state = pwm_state(level, self._rev[j], *slice_)
            if state == self._set[j]:
                continue
            self._set[j] = state
            on, sign, brake = state
            m.actuator_gainprm[j, 0] = 0
            m.actuator_biasprm[j, 0] = sign * on * p.stall_torque * p.battery / 6.0
            m.actuator_biasprm[j, 2] = -(1.0 if brake else on) * p.stall_torque / p.free_w
            cap = k_t * p.current_limit if on and math.isfinite(p.current_limit) else 10.0
            m.actuator_forcerange[j] = (-cap, cap)

    def step(self, seconds=0.001):
        for _ in range(round(seconds / self.p.dt)):
            self._motors()
            mujoco.mj_step(self.model, self.data)

    # --- sensors ---
    def _look(self, i):
        b, p = self.body[i], self.p
        mat = self.data.xmat[b].reshape(3, 3)
        groups = np.zeros(6, dtype=np.uint8)
        groups[0] = 1
        groups[2 - i] = self.n > 1
        bits = 0
        for bit, (x, y, _), rays in zip(BITS, p.opp_sensors, self._rays):
            ids, dist = np.zeros(3, dtype=np.int32), np.zeros(3)
            mujoco.mj_multiRay(self.model, self.data, self.data.xpos[b] + mat @ (x, y, p.opp_z), (rays @ mat.T).ravel(),
                               groups, 1, b, ids, dist, None, 3, p.opp_range)
            if ((ids >= 0) & (dist >= 0) & (dist <= p.opp_range)).any():
                bits |= bit
        return bits

    def sensors(self, i):
        """Bits for fw_run(). Off the ring the line sensors read dark, which the firmware takes for the ring."""
        if self.t >= self._next[i]:
            self._next[i] = self.t + self.p.opp_period
            self._seen[i] = [self._seen[i][1], self._look(i)]
        bits = self._seen[i][0]
        x, y = self.p.line_pos
        for bit, side in ((LINE_L, y), (LINE_R, -y)):
            if not self.p.ring_radius - self.p.border <= math.hypot(*self.point(i, x, side)) <= self.p.ring_radius:
                bits |= bit
        return bits

    # --- referee ---
    def contacts(self):
        """(robots touch, [robot i touches the ring side or the floor])."""
        c = self.data.contact
        geom = c.geom
        g = self._group[geom]
        touch = bool((((g[:, 0] == 1) & (g[:, 1] == 2)) | ((g[:, 0] == 2) & (g[:, 1] == 1))).any())
        out = (geom == self._floor) | ((geom == self._ring) & (c.pos[:, 2] < -0.002)[:, None])
        hit = np.concatenate((g[out[:, 0], 1], g[out[:, 1], 0]))
        return touch, [bool((hit == i + 1).any()) for i in range(self.n)]
