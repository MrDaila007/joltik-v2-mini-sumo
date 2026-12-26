# Mini sumo round simulation (MuJoCo, CPU)

Date: 2026-12-26. Stage 1 of the plan taken from the micro joltik playbook (`/media/user/D/Robots/micro-joltik-micro-sumo-robot/doc/design/13-sim-rl-playbook.md`).

**Model only.** Nothing here has been measured on the robot. Every number and its origin is in [sumo/params.py](sumo/params.py). Friction, sensor range and angle, motor stall torque and the loop period are assumed. Do not change the firmware on these results alone.

## How it works

- **Firmware.** `fw/harness.c` compiles the real `combat.c` and `tactics.c` for the PC. The combat loop of `main.c` and the default settings are cut out of the sources at build time, so there is no copy to maintain. If those places in the firmware change shape, the build stops with "marker not found". Buttons, IR start and stop, and the OLED are left out.
- **Motors.** DC motor line at pack voltage, 50 Hz PWM pulses as in `motors.c`: forward is drive/coast, reverse is drive/brake. The direction pin changes at once, the duty at the next PWM period.
- **Sensors.** Opponent sensors give yes/no, with range and cone angle. Off the ring the line sensors read dark, which the firmware takes for the ring.
- **Opponents.** Same body and motors as ours, scripted: `stationary` (must be pushed out), `circling`, `rammer`, `flanker` (drives to our side, then pushes). The moving ones know our true position, so they are harsher than a robot with real sensors.
- **Power cases.** DRV8874 on 2S and 3S, TA6586 on 2S. TA6586 on 3S is left out on purpose: that board is 2S only.

## Commands

From `sim/`, about 6 s of fight per second per process:

```bash
export UV_CACHE_DIR=/media/user/D/.cache/uv UV_OFFLINE=1
env -u PYTHONPATH uv sync
env -u PYTHONPATH uv run pytest -q
env -u PYTHONPATH uv run python -m sumo.run checks        # also: solo, bouts, pinned, sensitivity, matched [--n 80] [--jobs 8]
env -u PYTHONPATH uv run python -m sumo.render flanker side 1   # mp4 in out/
```

Results go to `results/`: `.txt` is the summary, `.json` has every round (not in git; the same seed gives the same round). Findings: [2026-12-26 report](results/2026-12-26-stage1.md).

## Not modelled

Battery sag, motor inductance, sensor misses and noise, wheel wear, loss of parts, the servo flags. The tyre contact is one point with a torsional friction term.
