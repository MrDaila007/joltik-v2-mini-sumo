# Concept sketch only: proportions estimated from the owner's screenshot (px -> mm, robot ~98 mm wide).
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Wedge, FancyArrow
S = 98 / (808 - 155)               # mm per px, outer body width ~98 mm
def p(x, y): return ((x - 155) * S, (700 - y) * S)   # y up = front
fig, axs = plt.subplots(1, 2, figsize=(13, 7))
for ax, after in zip(axs, (False, True)):
    body = [p(155, 700), p(155, 165), p(325, 60), p(640, 60), p(808, 165), p(808, 700)]
    ax.add_patch(Polygon(body, closed=True, fc="#e6e6e6", ec="#c9a400", lw=3))
    board = [p(168, 698), p(168, 172), p(330, 72), p(635, 72), p(795, 172), p(795, 698)]
    ax.add_patch(Polygon(board, closed=True, fc="#2b2b2b", ec="k"))
    ax.add_patch(Rectangle(p(358, 700), 245 * S, 320 * S, fc="#28408a"))        # module / battery area
    ax.text(*p(480, 560), "module", color="w", ha="center")
    for x, y in ((372, 160), (590, 160), (302, 668), (657, 668)):
        ax.add_patch(plt.Circle(p(x, y), 1.8, color="#f2c200"))
    ax.add_patch(Rectangle(p(448, 270), 68 * S, 95 * S, fc="#444"))             # TSOP / centre part
    ax.add_patch(Rectangle(p(549, 365), 55 * S, 55 * S, fc="#555"))
    ax.add_patch(Rectangle(p(696, 478), 90 * S, 95 * S, fc="#555"))
    ax.add_patch(Rectangle(p(180, 570), 38 * S, 110 * S, fc="#555"))
    # front centre + diagonal sensors (unchanged)
    for x in (430, 465, 500, 535): ax.add_patch(Rectangle(p(x - 4, 112), 8 * S, 8 * S, fc="#f2c200"))
    for i in range(4):
        ax.add_patch(Rectangle(p(220 + 30 * i - 4, 182 - 18 * i), 8 * S, 8 * S, fc="#f2c200"))
        ax.add_patch(Rectangle(p(740 - 30 * i - 4, 182 - 18 * i), 8 * S, 8 * S, fc="#f2c200"))
    if not after:
        ax.add_patch(Rectangle(p(185, 277), 70 * S, 70 * S, fc="#555"))            # left part under the red mark
        for xs in (300, 662):
            for y in (183, 218, 253, 288): ax.add_patch(Rectangle(p(xs - 4, y + 4), 8 * S, 8 * S, fc="#f2c200"))
        for xs, d in ((300, 180), (662, 0)):
            ax.add_patch(Wedge(p(xs, 235), 30, d - 12, d + 12, fc="r", alpha=.25))
        ax.set_title("Now: side sensor rows ~19 mm inside the edge\n(beam crosses the body wall -> sees the case)")
    else:
        ax.add_patch(Rectangle(p(282, 300), 70 * S, 70 * S, fc="#555"))            # left part moved inward
        ax.annotate("part moved inward", p(318, 265), p(330, 330), color="w", fontsize=8,
                    arrowprops=dict(arrowstyle="->", color="w"))
        for xs in (182, 781):
            for y in (215, 250, 285, 320): ax.add_patch(Rectangle(p(xs - 4, y + 4), 8 * S, 8 * S, fc="#f2c200"))
        for xs, side in ((182, -1), (781, 1)):
            x0, y0 = p(xs, 268)
            ax.add_patch(Rectangle((x0 - (6 if side < 0 else 0), y0 - 5), 6, 10, fc="#d33", ec="k"))   # sensor body at edge
            wx = 0 if side < 0 else 98
            ax.add_patch(Rectangle((wx - 1, y0 - 4), 2, 8, fc="w", ec="b"))                         # wall window
            ax.add_patch(Wedge((wx, y0), 30, (180 if side < 0 else 0) - 12, (180 if side < 0 else 0) + 12, fc="g", alpha=.25))
        ax.text(49, 75, "side sensors at the edge, just behind the chamfers\nlens at the wall window, 0-1 mm recess",
                ha="center", fontsize=8, color="w")
        ax.set_title("Proposed: sensors moved to the board edge\n(window in the wall, beam leaves the body freely)")
    ax.set_xlim(-30, 128); ax.set_ylim(-5, 110); ax.set_aspect("equal"); ax.set_xlabel("mm (approx.)")
    ax.text(49, 106, "FRONT", ha="center", weight="bold")
fig.suptitle("Joltik side opponent sensors: concept sketch (scaled from screenshot, not a CAD model)")
fig.tight_layout(); fig.savefig("2026-12-22-side-sensor-concept.png", dpi=110)
