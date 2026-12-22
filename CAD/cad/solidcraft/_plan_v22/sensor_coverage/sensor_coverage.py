#!/usr/bin/env python3
"""2D opponent-sensor coverage model for Joltik V2.

Robot frame: origin = wheel-axle midpoint (spin centre), f = forward, x = robot left.
Positive heading = toward the robot's left. Opponent = disc of radius R_OPP.
Cone half-angle and range are ASSUMPTIONS (no datasheet value); see the report.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np

OUT = Path(__file__).resolve().parents[4] / "reports"
R_OPP = 50.0      # opponent treated as a 100 mm disc
HALF = 8.0        # deg, assumed cone half-angle
RANGE = 400.0     # mm, assumed usable range on a dark robot (JS40F class)
RING_R = 335.0    # max robot-centre radius inside the 770 mm ring
BODY_MID = 29.0   # body centre is this far ahead of the axle (f from -18 to 75.5)
FRONT_F, SIDE_X, SIDE_F = 61.0, 48.5, 37.0  # measured from the assembly STEP


def layout(fx=18.0, fh=30.0, sh=90.0, centre=False, rear=False, sf=SIDE_F, sx=SIDE_X):
    """Sensors as (name, x, f, heading_deg). fh > 0 = toe-out, < 0 = crossed."""
    s = [("FL", fx, FRONT_F, fh), ("FR", -fx, FRONT_F, -fh),
         ("L", sx, sf, sh), ("R", -sx, sf, -sh)]
    if centre:
        s.append(("FC", 0.0, 66.0, 0.0))
    if rear:
        s.append(("BK", 0.0, -16.0, 180.0))
    return s


LAYOUTS = {
    "A current: front 30 out, sides 90": layout(),
    "B front 0 (parallel), sides 90": layout(fx=24, fh=0),
    "C front 5 out, sides 90": layout(fx=24, fh=5),
    "D front 0, sides 60": layout(fx=24, fh=0, sh=60, sf=52, sx=45),
    "E current + centre (GP9)": layout(centre=True),
    "F front 15 out + centre, sides 90": layout(fx=30, fh=15, centre=True),
    "G front 5 out + rear (GP9)": layout(fx=24, fh=5, rear=True),
}


def seen(s, x, f, half=HALF, rng=RANGE):
    """Boolean array: sensor s sees an opponent disc centred at (x, f)."""
    _, sx, sf, h = s
    dx, df = x - sx, f - sf
    d = np.hypot(dx, df)
    off = np.abs((np.degrees(np.arctan2(dx, df)) - h + 180) % 360 - 180)
    widen = np.degrees(np.arcsin(np.clip(R_OPP / np.maximum(d, 1e-9), 0, 1)))
    return (d - R_OPP <= rng) & ((off <= half + widen) | (d <= R_OPP))


def any_seen(lay, x, f, **kw):
    return np.logical_or.reduce([seen(s, x, f, **kw) for s in lay])


def polar(r, b):
    """Point at distance r, bearing b (deg, + left) from the BODY centre."""
    b = np.radians(b)
    return r * np.sin(b), BODY_MID + r * np.cos(b)


def max_gap_deg(lay, r, **kw):
    b = np.arange(-180, 180, 0.5)
    miss = ~any_seen(lay, *polar(r, b), **kw)
    if miss.all():
        return 360.0
    miss = np.roll(miss, -int(np.argmin(miss)))  # start on a detected bearing
    best = run = 0
    for m in miss:
        run = run + 1 if m else 0
        best = max(best, run)
    return best * 0.5


def dead_ahead(lay, **kw):
    """% of 130..450 mm (body-centre distance) dead ahead: (any front sensor, two or more)."""
    d = np.arange(130, 451, 2.0)
    n = sum(seen(s, *polar(d, 0 * d), **kw).astype(int) for s in lay if s[0].startswith("F"))
    return 100 * np.mean(n >= 1), 100 * np.mean(n >= 2)


def ring_samples(n=200_000, seed=1):
    """Random legal poses; returns opponent position in our robot frame."""
    g = np.random.default_rng(seed)

    def disc():
        r, a = RING_R * np.sqrt(g.random(n)), 2 * np.pi * g.random(n)
        return r * np.cos(a), r * np.sin(a)

    (ax, ay), (bx, by) = disc(), disc()
    keep = np.hypot(bx - ax, by - ay) >= 110
    dx, dy = (bx - ax)[keep], (by - ay)[keep]
    head = 2 * np.pi * g.random(dx.size)
    f = dx * np.cos(head) + dy * np.sin(head)
    x = -dx * np.sin(head) + dy * np.cos(head)
    return x, BODY_MID + f


def start_cases(n=4000, seed=2):
    """Opposite-quadrant starts. Returns {our heading rel. to ring centre: (dist, bearing)}."""
    g = np.random.default_rng(seed)
    a, b = np.radians(90 * g.random(n)), np.radians(180 + 90 * g.random(n))
    ax, ay, bx, by = 340 * np.cos(a), 340 * np.sin(a), 340 * np.cos(b), 340 * np.sin(b)
    dist = np.hypot(bx - ax, by - ay)
    to_opp = np.degrees(np.arctan2(by - ay, bx - ax))
    to_centre = np.degrees(np.arctan2(-ay, -ax))
    out = {}
    for name, rel in (("face centre", 0), ("side to centre", 90), ("back to centre", 180)):
        bearing = (to_opp - (to_centre + rel) + 180) % 360 - 180  # + = left
        out[name] = (dist, bearing)
    return out


def spin_to_detect(lay, dist, bearing, **kw):
    """(% seen without moving, median degrees of in-place spin, best direction; nan if never)."""
    turn = np.arange(0, 361, 2.0)
    res = []
    for sign in (1, -1):  # + = spin left
        x0, f0 = polar(dist, bearing)  # f0 from axle
        t = np.radians(sign * turn)[:, None]
        x = x0 * np.cos(t) - f0 * np.sin(t)
        f = x0 * np.sin(t) + f0 * np.cos(t)
        hit = any_seen(lay, x, f, **kw)
        res.append(np.where(hit.any(0), turn[hit.argmax(0)], np.inf))
    best = np.minimum(*res)
    med = np.median(best)
    return 100 * np.mean(best == 0), (np.nan if np.isinf(med) else med)


def self_check():
    s = ("t", 0.0, 0.0, 0.0)
    assert seen(s, np.array(0.0), np.array(300.0))
    assert not seen(s, np.array(0.0), np.array(-300.0))
    assert not seen(s, np.array(0.0), np.array(500.0))
    assert seen(("t", 0.0, 0.0, 90.0), np.array(300.0), np.array(0.0))  # +heading = left
    for k, lay in LAYOUTS.items():  # mirror symmetry
        g = np.linspace(-400, 400, 41)
        x, f = np.meshgrid(g + 0.37, g + 0.11)
        assert (any_seen(lay, x, f) == any_seen(lay, -x, f)).all(), k


def metrics():
    x, f = ring_samples()
    b = np.linspace(-180, 180, 721)
    r = np.linspace(120, 450, 100)
    rr, bb = np.meshgrid(r, b)
    ax, af = polar(rr, bb)
    print(f"half={HALF} range={RANGE}")
    print("| layout | P(seen now) % | blind 120-450 mm % | max gap @250 mm deg | ahead any/both % |")
    print("|---|---|---|---|---|")
    for k, lay in LAYOUTS.items():
        blind = 1 - np.average(any_seen(lay, ax, af), weights=rr)
        a1, a2 = dead_ahead(lay)
        print(f"| {k} | {100*any_seen(lay, x, f).mean():.1f} | {100*blind:.0f} "
              f"| {max_gap_deg(lay, 250):.0f} | {a1:.0f} / {a2:.0f} |")
    print("\nSensitivity: P(seen now) % ; dead-ahead any/both %")
    cases = [(h, rg) for h in (3, 8, 15) for rg in (400, 600)]
    print("| layout | " + " | ".join(f"{h} deg, {rg} mm" for h, rg in cases) + " |")
    print("|---" * (len(cases) + 1) + "|")
    for k, lay in LAYOUTS.items():
        cells = []
        for h, rg in cases:
            a1, a2 = dead_ahead(lay, half=h, rng=rg)
            cells.append(f"{100*any_seen(lay, x, f, half=h, rng=rg).mean():.0f}; {a1:.0f}/{a2:.0f}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    st = start_cases()
    print("\nStart: % seen without moving / median spin deg")
    for rg in (400, 600, 770):
        print(f"range {rg}: | layout | " + " | ".join(st) + " |")
        for k, lay in LAYOUTS.items():
            cells = ["%.0f%% / %.0f" % spin_to_detect(lay, *st[n], rng=rg) for n in st]
            print(f"| {k} | " + " | ".join(cells) + " |")


def plot_maps():
    g = np.linspace(-500, 500, 501)
    x, f = np.meshgrid(g, g)
    cmap = ListedColormap(["#f0efec", "#9ec5f4", "#3987e5", "#104281"])
    fig, axes = plt.subplots(2, 4, figsize=(17, 9), constrained_layout=True)
    for ax, (name, lay) in zip(axes.flat, LAYOUTS.items()):
        n = sum(seen(s, x, f).astype(int) for s in lay)
        im = ax.imshow(np.minimum(n, 3), origin="lower", extent=[g[0], g[-1]] * 2,
                       cmap=cmap, vmin=-0.5, vmax=3.5, interpolation="nearest")
        ax.plot([49, 49, -49, -49, 49], [-18, 75.5, 75.5, -18, -18], color="#0b0b0b", lw=1)
        for s in lay:
            h = np.radians(s[3])
            ax.plot([s[1], s[1] + 90 * np.sin(h)], [s[2], s[2] + 90 * np.cos(h)],
                    color="#eb6834", lw=1.5)
        ax.invert_xaxis()  # robot left on the left of the picture
        ax.set_title(name, fontsize=10)
        ax.set_xlabel("x, mm (+ robot left)")
        ax.set_ylabel("forward, mm")
    for ax in axes.flat[len(LAYOUTS):]:
        ax.axis("off")
    cb = fig.colorbar(im, ax=axes, ticks=[0, 1, 2, 3], shrink=0.6)
    cb.set_label("sensors seeing a 100 mm opponent centred here (3 = 3+)")
    fig.suptitle(f"Coverage, assumed half-angle {HALF:.0f} deg, range {RANGE:.0f} mm")
    fig.savefig(OUT / "2026-12-22-sensor-coverage-maps.png", dpi=110)


def plot_sweep():
    x, f = ring_samples(60_000)
    heads = np.arange(-20, 31, 2.5)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), constrained_layout=True)
    for half, col in ((3, "#2a78d6"), (8, "#1baf7a"), (15, "#eda100")):
        lays = [layout(fx=24, fh=h) for h in heads]
        axes[0].plot(heads, [100 * any_seen(l, x, f, half=half).mean() for l in lays],
                     color=col, lw=2, label=f"half-angle {half} deg")
        axes[1].plot(heads, [dead_ahead(l, half=half)[1] for l in lays],
                     color=col, lw=2, label=f"half-angle {half} deg")
    axes[0].set_title("P(opponent seen now), random poses, %")
    axes[1].set_title("Dead ahead 130-450 mm seen by BOTH front sensors, %")
    for ax in axes:
        ax.set_xlabel("front pair heading, deg (+ toe-out, - crossed)")
        ax.axvline(30, color="#888", ls="--", lw=1)
        ax.grid(alpha=0.25)
        ax.set_ylim(bottom=0)
        ax.legend(frameon=False)
    fig.savefig(OUT / "2026-12-22-sensor-coverage-front-sweep.png", dpi=110)


if __name__ == "__main__":
    self_check()
    metrics()
    plot_maps()
    plot_sweep()
