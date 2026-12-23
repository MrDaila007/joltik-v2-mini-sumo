#!/usr/bin/env python3
"""Published 4/5-sensor patterns against the built v22 layout (model: sensor_coverage.py).

Same assumptions as sensor_coverage.py (2D, 100 mm disc, cone half-angle and range assumed).
Only the headings come from the sources; positions are Joltik's (front pair +/-17 mm).
"""
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np

import sensor_coverage as sc

FX = 17.0  # built v22 front pair


def lay(front=5.0, **kw):
    return sc.layout(fx=FX, fh=front, **kw)


LAYOUTS = {
    "4a built v22: front 5 out": lay(5),
    "4b front parallel 0": lay(0),
    "4c front crossed 35": lay(-35),
    "4d front 35 out (InvisiblePower)": lay(35),
    "4e front 15 out": lay(15),
    "4f old v21: 30 out, 18 mm": sc.layout(fx=18, fh=30),
    "5a built + centre (GP9)": lay(5, centre=True),
    "5b centre + diag 25": lay(25, centre=True),
    "5c centre + diag 40 (WapolBot)": lay(40, centre=True),
    "5d centre + diag 15": lay(15, centre=True),
    "5e built + rear (GP9)": lay(5, rear=True),
}
NOTE = "half {h} deg, range {r} mm"


def ahead_code(l, x, f):
    """True where firmware can say 'ahead': centre sensor on, or (no centre) both front on."""
    s = {n: sc.seen((n, *rest), x, f, half=sc.HALF, rng=sc.RANGE) for n, *rest in l}
    return s["FC"] if "FC" in s else s["FL"] & s["FR"]


def metrics(l):
    x, f = sc.ring_samples(60_000)
    kw = dict(half=sc.HALF, rng=sc.RANGE)
    rr, bb = np.meshgrid(np.linspace(130, 450, 65), np.linspace(-60, 60, 241))
    hit = sc.any_seen(l, *sc.polar(rr, bb), **kw)
    b = np.arange(-60, 60.1, 0.5)
    win = ahead_code(l, *sc.polar(250.0, b)).sum() * 0.5
    st = sc.start_cases()
    return (100 * sc.any_seen(l, x, f, **kw).mean(),
            100 * (1 - np.average(hit, weights=rr)),       # holes in the +/-60 deg front arc
            sc.max_gap_deg(l, 250, **kw),
            *sc.dead_ahead(l, **kw),
            win,
            sc.spin_to_detect(l, *st["face centre"], **kw)[0],
            sc.spin_to_detect(l, *st["side to centre"], **kw)[1])


def run(half, rng):
    sc.HALF, sc.RANGE = half, rng
    return {k: metrics(l) for k, l in LAYOUTS.items()}


def self_check():
    b4, c5 = LAYOUTS["4a built v22: front 5 out"], LAYOUTS["5a built + centre (GP9)"]
    assert len(b4) == 4 and len(c5) == 5
    assert ahead_code(c5, np.array(0.0), np.array(300.0))
    g = np.linspace(-400, 400, 41)
    x, f = np.meshgrid(g + 0.37, g + 0.11)
    for k, l in LAYOUTS.items():
        assert (sc.any_seen(l, x, f) == sc.any_seen(l, -x, f)).all(), k


def plot_maps():
    sc.HALF, sc.RANGE = 8.0, 400.0
    names = ["4a built v22: front 5 out", "4c front crossed 35", "4d front 35 out (InvisiblePower)",
             "5a built + centre (GP9)", "5c centre + diag 40 (WapolBot)", "5e built + rear (GP9)"]
    g = np.linspace(-500, 500, 501)
    x, f = np.meshgrid(g, g)
    cmap = ListedColormap(["#f0efec", "#9ec5f4", "#3987e5", "#104281"])
    fig, axes = plt.subplots(2, 3, figsize=(13, 8.6), constrained_layout=True)
    for ax, name in zip(axes.flat, names):
        l = LAYOUTS[name]
        n = sum(sc.seen(s, x, f, half=8, rng=400).astype(int) for s in l)
        im = ax.imshow(np.minimum(n, 3), origin="lower", extent=[g[0], g[-1]] * 2,
                       cmap=cmap, vmin=-0.5, vmax=3.5, interpolation="nearest")
        ax.plot([49, 49, -49, -49, 49], [-18, 75.5, 75.5, -18, -18], color="#0b0b0b", lw=1)
        for s in l:
            h = np.radians(s[3])
            ax.plot([s[1], s[1] + 90 * np.sin(h)], [s[2], s[2] + 90 * np.cos(h)], color="#eb6834", lw=1.5)
        ax.invert_xaxis()
        ax.set_title(name, fontsize=10)
        ax.set_xlabel("x, mm (+ robot left)")
        ax.set_ylabel("forward, mm")
    cb = fig.colorbar(im, ax=axes, ticks=[0, 1, 2, 3], shrink=0.6)
    cb.set_label("sensors seeing a 100 mm opponent centred here (3 = 3+)")
    fig.suptitle("Coverage, assumed half-angle 8 deg, range 400 mm")
    fig.savefig(sc.OUT / "2026-12-23-sensor-best-practice-maps.png", dpi=110)


def plot_bars(res):
    panels = [(0, "Seen now, random poses, % (higher better)"),
              (1, "Front arc +/-60 deg not seen, % (lower better)"),
              (5, "'Ahead' code width at 250 mm, deg")]
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.6), sharey=True, constrained_layout=True)
    names = list(LAYOUTS)
    y = np.arange(len(names))
    for ax, (i, title) in zip(axes, panels):
        for off, half, col in ((-0.27, 3, "#2a78d6"), (0, 8, "#1baf7a"), (0.27, 15, "#eda100")):
            ax.barh(y + off, [res[half, 400][n][i] for n in names], 0.26, color=col,
                    label=f"half-angle {half} deg")
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", alpha=0.25)
    axes[0].set_yticks(y, names)
    axes[0].invert_yaxis()
    axes[2].legend(frameon=False)
    fig.suptitle("Range 400 mm (assumed)")
    fig.savefig(sc.OUT / "2026-12-23-sensor-best-practice-metrics.png", dpi=110)


if __name__ == "__main__":
    self_check()
    res = {(h, r): run(h, r) for h in (3, 8, 15) for r in (400, 800)}
    for (h, r), table in res.items():
        print(f"\n### {NOTE.format(h=h, r=r)}")
        print("| layout | seen now % | front arc holes % | max gap @250 deg | ahead any/both % "
              "| 'ahead' width deg | start facing: at once % | side-on: median spin deg |")
        print("|---" * 8 + "|")
        for k, (p, hole, gap, any_, both, win, atonce, spin) in table.items():
            print(f"| {k} | {p:.0f} | {hole:.0f} | {gap:.0f} | {any_:.0f} / {both:.0f} | {win:.0f} "
                  f"| {atonce:.0f} | {spin:.0f} |")
    plot_maps()
    plot_bars(res)
