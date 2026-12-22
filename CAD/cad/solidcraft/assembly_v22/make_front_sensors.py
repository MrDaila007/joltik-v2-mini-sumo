"""Run with: freecad -c make_front_sensors.py < /dev/null
Writes front_sensors.step: the modelled front sensors of the original assembly re-posed to the v22 heading (robot frame)."""
import os, sys
import Part
from FreeCAD import Vector as V

HERE = os.path.dirname(os.path.abspath("/media/user/D/Robots/joltik-v2-mini-sumo/CAD/cad/solidcraft/assembly_v22/make_front_sensors.py"))
sys.path.insert(0, HERE + "/../chassis_v22")
import chassis_features as cf

ORIG = HERE + "/../../../../PCB/.work/cadrev/orig.step"
ASM_ORIGIN = V(621.1123884806129, -1313.9024916483008, 856.9585297210882)
SRC_LENS = V(20.74, 23.04, 0)  # lens-pair centre of the original 30 deg sensor, in its (u, d) frame
offset = V(cf.ORIGIN[0], cf.ORIGIN[1], 0)

sensor = []
for so in Part.read(ORIG).Solids:
    s = so.copy()
    s.translate(-ASM_ORIGIN)
    b = s.BoundBox
    if 20 < b.Center.x < 48 and -6 < b.Center.y < 32 and 2 < b.Center.z < 24 and b.XLength < 30:
        s.translate(-offset)
        s.rotate(V(), V(0, 0, 1), 30)  # undo the old toe-out
        s.translate(-SRC_LENS)
        sensor.append(s)
assert len(sensor) == 26, len(sensor)
left = Part.makeCompound(sensor)
_, (fx, fy), *_ = cf.sensor_frames()[0]
left.rotate(V(), V(0, 0, 1), -cf.HEADING)
left.translate(V(fx, fy, 0) + offset)
mid = cf.ORIGIN[0] + cf.native.WIDTH / 2
right = left.mirror(V(mid, 0, 0), V(1, 0, 0))
Part.makeCompound(list(left.Solids) + list(right.Solids)).exportStep(HERE + "/front_sensors.step")
for n, c in (("left", left), ("right", right)):
    print(n, c.BoundBox)
