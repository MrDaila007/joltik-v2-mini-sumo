import pytest
from sumo.firmware import FL, FR, L, LINE_L, LINE_R, ON_RING, R, Firmware, cut


def trace(fw, ms, sensors):
    return [fw.run(1000, sensors)[:2] for _ in range(ms)]


def started(**kw):
    """Past the default tactic: 150 ms ahead, 50 stop, 200 wait for a front sensor."""
    fw = Firmware(**kw)
    trace(fw, 410, ON_RING)
    return fw


def test_default_tactic_then_search():
    out = trace(Firmware(), 420, ON_RING)
    assert out[0] == out[148] == (125, 125)
    assert out[160] == (0, 0)
    assert out[419] == (-100, 100)


def test_backoff_sequence_ignores_sensors_while_it_sleeps():
    fw = started()
    out = trace(fw, 20, ON_RING & ~LINE_L)
    assert out[-1] == (-160, -160)
    out = trace(fw, 640, ON_RING)
    assert out[100] == (-160, -160) and out[200] == (0, 0) and out[260] == (125, -125) and out[560] == (125, 125)


def test_front_push_ramps_with_the_loop_period():
    # one after the other: the C code has static state
    assert trace(started(loop_us=100), 10, ON_RING | FL | FR)[-1][0] > 280
    assert trace(started(loop_us=2000), 10, ON_RING | FL | FR)[-1][0] < 210


@pytest.mark.parametrize("side,want", [(L, (-125, 125)), (R, (125, -125))])
def test_side_contact_spins_without_a_limit(side, want):
    assert set(trace(started(), 5000, ON_RING | side)[5:]) == {want}


def test_cut_rejects_changed_firmware():
    with pytest.raises(ValueError):
        cut("a b", "x", "b")
