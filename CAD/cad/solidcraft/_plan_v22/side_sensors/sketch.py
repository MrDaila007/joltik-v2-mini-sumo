# Concept study sketches, robot frame (base plate min = 0, +X robot left, +Y rearwards, +Z up), mm.
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, Wedge
from pathlib import Path
# inputs: A = assumed
WALL, RECESS, D_OPT, T_PCB, BODY, PIN_END = 98.0, 0.46, 3.0, 1.6, 4.04, 10.04
EDGE_IN, Z_BOT, A_LENS, Y_C = 2.1, 25.0, 10.0, 35.05      # edge inset, board bottom, pin-to-lens (A)
PIN_X = WALL - RECESS - D_OPT - T_PCB - BODY              # pin row
EDGE = PIN_X + EDGE_IN; Z_PIN = Z_BOT - 1.27; Z_LENS = Z_PIN - A_LENS
assert abs(PIN_X - 88.9) < 1e-6 and abs(EDGE - 91) < 1e-6
assert 4.79 < Z_LENS < 17.71, "lens outside existing panel window"
assert PIN_X - 86.2 > 2.5, "too close to RP2040 header row"
def box(ax, x0, x1, y0, y1, c, label=None, a=1.0):
    ax.add_patch(R((x0, y0), x1-x0, y1-y0, fc=c, ec="k", lw=.7, alpha=a))
    if label: ax.text((x0+x1)/2, (y0+y1)/2, label, ha="center", va="center", fontsize=7)
def dim(ax, x0, x1, y, txt, lx=None):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=.8, shrinkA=0, shrinkB=0))
    ax.text((x0+x1)/2 if lx is None else lx, y, txt, ha="center", va="bottom", fontsize=7)
out = Path(__file__).resolve().parents[4] / "reports"
# top view
fig, ax = plt.subplots(figsize=(10, 9))
box(ax, 0, 98, 0, 87.3, "none"); box(ax, 0, 1, 0.9, 57.3, "#888"); box(ax, 97, 98, 0.9, 57.3, "#888")
box(ax, 98-EDGE, EDGE, 20.3, 58.4, "#9c9", "main board 84 x 38 (was 80)", .45)
box(ax, 64, 87.5, 26.6, 44.6, "#99c", "RP2040\n(pin row X 86.2)", .6)
box(ax, 22.8, 44.8, 6, 26.3, "#fc8", "front angled\nsensor", .7); box(ax, 52, 74, 6, 26.3, "#fc8", "front angled\nsensor", .7)
box(ax, 74.5, 88, 20.2, 55.3, "none"); ax.text(81, 52, "weight\n(below)", fontsize=6, ha="center")
for x in (1.5, 77.5): box(ax, x, x+19, 58.5, 85.5, "#444", None, .5)
for x in (2.4, 88.4): box(ax, x, x+7.2, 2.5, 15.3, "#ccc", "line", .7)
for m in (1, -1):
    X = lambda v: v if m > 0 else 98 - v
    def b(a, c, y0, y1, col): box(ax, min(X(a), X(c)), max(X(a), X(c)), y0, y1, col)
    b(PIN_X-.32, PIN_X+1.5, Y_C-3.8, Y_C+3.8, "#f2c200"); b(PIN_X+1.5, PIN_X+BODY, Y_C-3.8, Y_C+3.8, "#222")
    b(PIN_X+BODY, PIN_X+BODY+T_PCB, Y_C-8.85, Y_C+8.85, "#d33"); b(PIN_X+BODY+T_PCB, WALL-RECESS, Y_C-4, Y_C+4, "#f88")
    ax.add_patch(Wedge((X(98), Y_C), 20, -25 if m > 0 else 155, 25 if m > 0 else 205, fc="g", alpha=.18))
for x in (11.5, 86.5):
    for y in (22.76, 47.78): ax.add_patch(plt.Circle((x, y), 1.25, fc="w", ec="k"))
dim(ax, PIN_X, 98, 14, f"{98-PIN_X:.1f}", 108); dim(ax, PIN_X, EDGE, 18, f"{EDGE_IN}", 108); dim(ax, 0, 98, -5, "98.0 overall")
ax.plot([PIN_X]*2, [13, 31], "k:", lw=.6); ax.plot([98]*2, [13, 26], "k:", lw=.6)
ax.text(108, Y_C, f"Y {Y_C}\nwindow\nY 25.8..44.3", fontsize=7, ha="center", va="bottom")
ax.set_xlim(-22, 122); ax.set_ylim(95, -12); ax.set_aspect("equal"); ax.set_title("Top view, front at top (robot +X = right of picture)")
ax.set_xlabel("X, mm"); ax.set_ylabel("Y, mm"); fig.tight_layout(); fig.savefig(out/"2026-12-22-side-sensor-top.png", dpi=130)
# cross-section at Y = 35
fig, ax = plt.subplots(figsize=(10, 7))
box(ax, 70, 98, 0, 3, "#888", "base plate"); box(ax, 97, 98, 3, 4.79, "#888"); box(ax, 97, 98, 17.71, 27, "#888")
box(ax, 74.5, 88, 4.9, 14.9, "#bbb", "weight boost"); box(ax, 70, EDGE, Z_BOT, Z_BOT+1.6, "#9c9", "main board")
box(ax, 70, 97, 27, 28, "#666"); ax.text(75, 28.3, "top plate Z 27..28 (opening to be widened)", fontsize=7)
box(ax, PIN_X+1.5, PIN_X+BODY, Z_BOT-2.5, Z_BOT, "#222")
box(ax, PIN_X-.32, PIN_X+.32, Z_PIN-.3, Z_BOT+3, "#f2c200"); box(ax, PIN_X, PIN_X+BODY+T_PCB+1, Z_PIN-.32, Z_PIN+.32, "#f2c200")
ax.plot([PIN_X+BODY+T_PCB+1, PIN_X+PIN_END], [Z_PIN]*2, "r:", lw=2); ax.text(99, Z_PIN, "trim pins\n(factory end 98.9)", fontsize=7, color="r", va="center")
x = PIN_X+BODY; box(ax, x, x+T_PCB, Z_LENS-2.6, Z_PIN+1.6, "#d33", None, .8); box(ax, x+T_PCB, WALL-RECESS, Z_LENS-2.5, Z_LENS+2.5, "#f88")
ax.add_patch(Wedge((98, Z_LENS), 9, -25, 25, fc="g", alpha=.18))
ax.plot([89, 97], [20.5]*2, "b--", lw=1); ax.text(80.5, 20.5, "side-panel screw Z 20.5\n(Y 29.5 / 41.3): conflict", fontsize=7, color="b", va="center")
dim(ax, PIN_X, 98, 33, f"pin row {98-PIN_X:.1f} inside outer face")
dim(ax, PIN_X, PIN_X+BODY, 30.5, f"{BODY}", PIN_X+1); dim(ax, x, x+T_PCB, 31.5, f"{T_PCB}"); dim(ax, x+T_PCB, WALL-RECESS, 30.5, f"{D_OPT} (A)")
ax.plot([98, 104], [Z_LENS]*2, "k:", lw=.6); ax.text(104, Z_LENS, f"lens Z {Z_LENS:.1f} (A)\npanel window\nZ 4.8..17.7", fontsize=7, va="center")
ax.set_xlim(70, 112); ax.set_ylim(-1, 36); ax.set_aspect("equal"); ax.set_title("Section at Y 35, robot +X side: right-angle header on the BOTTOM of the board")
ax.set_xlabel("X, mm"); ax.set_ylabel("Z, mm (ground = -4.5)"); fig.tight_layout(); fig.savefig(out/"2026-12-22-side-sensor-section.png", dpi=130)
