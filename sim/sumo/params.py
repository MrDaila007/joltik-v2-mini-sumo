"""All simulation numbers, SI units. Nothing here is measured on the robot.
[CAD] model geometry, [CALC] CAD calculation with assumed part masses, [RULES] docs/rules/mini-sumo-10x10.md,
[DS] datasheet, [FW] firmware source, [ASSUMED] a guess: sweep it, replace it after a measurement.

Robot frame: x forward, y left, z up from the ground; origin at the middle of the footprint.
CAD frame (front is -Y, ground at Z -4.5 mm): x = 43.4 - Y, y = X - 49, z = Z + 4.5."""
from dataclasses import dataclass, replace
import math


@dataclass(frozen=True)
class Params:
    # ring [RULES]
    ring_radius: float = 0.385
    border: float = 0.025
    ring_height: float = 0.025
    barrier_gap: float = 0.5
    barrier_height: float = 0.10        # [ASSUMED] tall enough for the opponent sensors to see it

    # friction, all [ASSUMED]
    mu_tyre: float = 0.8                # silicone on the ring; sweep 0.5..1.2
    mu_blade: float = 0.3               # steel edge on the ring
    mu_body: float = 0.3                # robot against robot
    tyre_torsion: float = 0.005         # m, resistance of the 19 mm wide tyre to turning on the spot

    # body
    mass: float = 0.495                 # [ASSUMED] target after ballast trimming; CAD estimate is 531 g with boosts
    com: tuple = (-0.0007, 0.0, 0.0164)  # [CALC] CAD/reports/2026-12-22-v22-sensors-ballast.md
    inertia_box: tuple = (0.085, 0.085, 0.030)  # [ASSUMED] equivalent box
    half_length: float = 0.0469         # [CAD]
    half_width: float = 0.049           # [CAD]
    floor_z: float = 0.0045             # [CAD] base plate underside
    top_z: float = 0.050                # [ASSUMED] board, OLED and cover
    blade_tip: tuple = (0.0460, 0.00144)  # [CAD] lower edge (x, z) of the front plate, robot level
    blade_top: tuple = (0.0225, 0.0412)   # [CAD] upper edge, 60 deg to the floor
    axle_x: float = -0.0286             # [CAD]
    wheel_y: float = 0.038              # [CAD] middle of the tyre
    wheel_radius: float = 0.0135        # [CAD]
    wheel_half_width: float = 0.0095    # [CAD]
    wheel_mass: float = 0.019           # [CALC] disc 12.7 g + tyre 6.3 g

    # sensors: (x, y, yaw deg) [CAD]
    opp_sensors: tuple = ((0.0324, 0.017, 5), (0.0324, -0.017, -5), (0.0084, 0.0485, 90), (0.0084, -0.0485, -90))
    opp_z: float = 0.0165               # [CAD]
    opp_range: float = 0.40             # [ASSUMED] trimmer; [DS] black sheet 0.15..0.60, white 0.40..1.40
    opp_half_angle: float = 8.0         # [ASSUMED] deg
    opp_period: float = 0.005           # [ASSUMED] output refresh, and the delay of the output
    line_pos: tuple = (0.0344, 0.043)   # [CAD] x, +-y

    # motors: 2 x Pololu #3063 50:1 HPCB 6 V
    no_load_w: float = 650 * 2 * math.pi / 60  # [DS] at 6 V
    stall_torque: float = 0.6 * 0.0980665      # [ASSUMED] N*m at 6 V; Pololu extrapolates 0.74 kg*cm
    stall_current: float = 1.5                 # [DS] A at 6 V, extrapolated
    no_load_current: float = 0.15              # [DS] A at 6 V; taken as constant friction in the gearbox
    rotor_inertia: float = 2.0e-5              # [ASSUMED] kg*m^2 at the wheel
    battery: float = 7.6                       # V, 2S LiHV nominal; no sag modelled
    current_limit: float = 1.52                # A per motor, DRV8874 I_TRIP [CALC]; inf for TA6586
    pwm_hz: float = 50.0                       # [FW] rp2040_zero.overlay

    loop_us: int = 100                  # [ASSUMED] firmware main loop period
    dt: float = 0.0005

    @property
    def friction_torque(self):
        return self.stall_torque * self.no_load_current / self.stall_current

    @property
    def free_w(self):
        """Speed at 6 V without friction, so that with it the motor still runs at no_load_w."""
        return self.no_load_w / (1 - self.no_load_current / self.stall_current)

    def with_(self, **kw):
        return replace(self, **kw)


DRV_2S = Params()
DRV_3S = Params(battery=11.4)
TA_2S = Params(current_limit=math.inf)
# TA6586 on 3S is not here on purpose: the board is 2S only
POWER = {"DRV8874 2S": DRV_2S, "DRV8874 3S": DRV_3S, "TA6586 2S": TA_2S}
