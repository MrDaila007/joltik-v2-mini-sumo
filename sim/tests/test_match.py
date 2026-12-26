import pytest
from sumo.match import Referee, play, solo
from sumo.params import DRV_2S

A, B = (-0.2, 0, 0), (0.2, 0, 0)


@pytest.mark.parametrize("touch,out,want", [
    (True, [False, True], "win_push"), (False, [False, True], "win_selfout"),
    (True, [True, False], "loss_pushed"), (False, [True, False], "loss_selfout"),
    (True, [True, True], "draw_both_out"), (True, [False, False], None)])
def test_referee_ring_out(touch, out, want):
    assert Referee([A, B]).update(1.0, [A, B], touch, out) == want


def run(ref, ours, theirs, touch, seconds):
    for ms in range(0, int(seconds * 1000), 10):
        t = ms / 1000
        got = ref.update(t, [ours(t), theirs(t)], touch, [False, False])
        if got:
            return got, t


def test_referee_time_limits():
    spin = lambda t: (0, 0, 10 * t)
    drive = lambda t: (0.05 * (int(t) % 2), 0, 0)
    assert run(Referee([A, B]), spin, lambda t: B, True, 20) == ("win_motionless", 5.0)
    assert run(Referee([A, B]), lambda t: A, spin, True, 20) == ("loss_motionless", 5.0)
    assert run(Referee([A, B]), spin, spin, False, 20) == ("replay_no_contact", 10.0)
    assert run(Referee([A, B]), spin, spin, True, 20)[0] == "replay_interlock"
    assert run(Referee([A, B]), drive, drive, True, 100)[0] == "draw_timeout"


def test_round_repeats_with_the_same_seed():
    assert play(DRV_2S, "flanker", "pinned", 3) == play(DRV_2S, "flanker", "pinned", 3)
    assert solo(DRV_2S, "face", 1, seconds=2) == solo(DRV_2S, "face", 1, seconds=2)
