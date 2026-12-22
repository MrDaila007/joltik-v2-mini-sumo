"""Interference, envelope and sensor beam clipping for the v22 assembly.
Run: freecad -c check_v22.py < /dev/null   (needs PCB/.work/cadv22/asm_v22.step from build_v22_assembly.py --out, and orig.step)"""
import math, sys
import Part
from FreeCAD import Vector as V

ROOT = "/media/user/D/Robots/joltik-v2-mini-sumo"
sys.path.insert(0, ROOT + "/CAD/cad/solidcraft/chassis_v22")
import chassis_features as cf

O = V(621.1123884806129, -1313.9024916483008, 856.9585297210882)
asm = Part.read(ROOT + "/PCB/.work/cadv22/asm_v22.step").Solids
# purchased bodies from the original assembly: everything except custom parts and the old front sensors
CUSTOM = {0, 1, 2, 3, 4, 8, 9, 13, 14, 121, 122, 123, 124, 125, 127, 132, 133, 134}
bought = []
for i, so in enumerate(Part.read(ROOT + "/PCB/.work/cadrev/orig.step").Solids):
    if i in CUSTOM or 67 <= i <= 118:
        continue
    s = so.copy()
    s.translate(-O)
    bought.append(s)


def name(s):
    b = s.BoundBox
    return "v%d X%.1f..%.1f Y%.1f..%.1f Z%.1f..%.1f" % (s.Volume, b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax)


def is_front_sensor(b):
    return b.XMin > 22 and b.XMax < 76 and b.YMin > 9 and b.YMax < 24.5 and b.ZMin > 4.8 and b.ZMax < 19.5


allb = [("asm", i, s) for i, s in enumerate(asm)] + [("orig", i, s) for i, s in enumerate(bought)]
new = [(g, i, s) for g, i, s in allb if g == "asm" and (i == 1 or (90 <= i) )]
print("== overlaps of changed bodies (chassis, ballast, shims, front sensors), > 0.05 mm3")
done = set()
for g, i, a in new:
    for g2, j, b in allb:
        if (g2, j) == (g, i) or ((g2, j), (g, i)) in done:
            continue
        done.add(((g, i), (g2, j)))
        if is_front_sensor(a.BoundBox) and is_front_sensor(b.BoundBox):
            continue
        if not a.BoundBox.intersect(b.BoundBox):
            continue
        v = a.common(b).Volume
        if v > 0.05:
            print("%.2f | %s %d %s | %s %d %s" % (v, g, i, name(a), g2, j, name(b)))

every = Part.makeCompound([s for _, _, s in allb]).BoundBox
print("== envelope X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (every.XMin, every.XMax, every.YMin, every.YMax, every.ZMin, every.ZMax))

print("== beams: cone from each lens aperture, obstacles = all non-front-sensor bodies ahead")
mid = cf.ORIGIN[0] + cf.native.WIDTH / 2
_, (fx, fy), u, d, _ = cf.sensor_frames()[0]
fwd = V(-d[0], -d[1], 0)
obstacles = [(g, i, s) for g, i, s in allb if not is_front_sensor(s.BoundBox) and s.BoundBox.YMin < 24]
for du, depth, r in ((-4.33, 0.50, 2.87), (4.32, 0.0, 2.0)):  # lens offsets from the pair centre (measured from the model)
    apex = V(fx + cf.ORIGIN[0], fy + cf.ORIGIN[1], 12.38) + V(u[0], u[1], 0) * du - fwd * depth
    for half in (8, 15):
        length = 120.0
        cone = Part.makeCone(r, r + length * math.tan(math.radians(half)), length, apex + fwd * 0.05, fwd)
        for side, c in (("left", cone), ("right", cone.mirror(V(mid, 0, 0), V(1, 0, 0)))):
            hits, near = [], []
            for g, i, s in obstacles:
                if not c.BoundBox.intersect(s.BoundBox):
                    continue
                v = c.common(s).Volume
                if v > 0.05:
                    hits.append("%.1f mm3 %s %d %s" % (v, g, i, name(s)))
                elif g == "asm" and i in (1, 3):
                    near.append("%s %.2f" % ("chassis" if i == 1 else "front plate", c.distToShape(s)[0]))
            print(side, "lens x=%.2f" % apex.x, "r", r, "half", half, "hits:", hits or "none", "clear mm:", near)
