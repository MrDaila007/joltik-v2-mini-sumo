import math
import pytest
from sumo.checks import top_speed
from sumo.firmware import FL, FR, L, LINE_L, LINE_R, R
from sumo.params import DRV_2S, DRV_3S
from sumo.world import World, pwm_state


def look(w):
    w.step(0.012)
    w.sensors(0)
    w.step(0.006)
    w.sensors(0)
    w.step(0.006)
    return w.sensors(0)


@pytest.mark.parametrize("x,y,want", [(0.25, 0, FL | FR), (0, 0.25, L), (0, -0.25, R), (-0.25, 0, 0), (0.60, 0, 0)])
def test_opponent_sensors(x, y, want):
    w = World(DRV_2S.with_(ring_radius=1.0))
    w.place(0, 0, 0, 0)
    w.place(1, x, y, 0)
    assert look(w) == want | LINE_L | LINE_R


def test_line_sensors_left_side_on_white():
    w = World(DRV_2S, 1)
    w.place(0, 0, 0.330, 0)
    assert w.sensors(0) & (LINE_L | LINE_R) == LINE_R


def test_wheel_load_share_matches_cad():
    w = World(DRV_2S, 1)
    w.place(0, 0, 0, 0)
    w.step(0.5)
    p = DRV_2S
    tip = p.blade_tip[0] - 0.001
    share = (tip - p.com[0]) / (tip - p.axle_x)
    assert share == pytest.approx(332 / 531, abs=0.01)
    assert w.pitch(0) == pytest.approx(-math.degrees(math.atan(p.blade_tip[1] / (tip - p.axle_x))), abs=0.3)


def test_pwm_forward_coasts_and_reverse_brakes():
    assert pwm_state(0.5, False, 0.0, 0.1) == (1.0, 1, False)
    assert pwm_state(0.5, False, 0.8, 0.9) == (0.0, 1, False)
    assert pwm_state(0.5, True, 0.0, 0.1) == (0.0, -1, True)
    assert pwm_state(0.5, True, 0.8, 0.9) == (1.0, -1, True)


def test_full_speed_is_the_no_load_speed_at_pack_voltage():
    for p in (DRV_2S, DRV_3S):
        ideal = p.free_w * (p.battery / 6 - 0.1) * p.wheel_radius
        assert 0.85 * ideal < top_speed(p)["v"] <= 1.02 * ideal


def test_contacts_out():
    w = World(DRV_2S)
    w.place(0, 0, 0, 0)
    w.place(1, 0.6, 0, 0)
    w.step(0.2)
    assert w.contacts() == (False, [False, True])
