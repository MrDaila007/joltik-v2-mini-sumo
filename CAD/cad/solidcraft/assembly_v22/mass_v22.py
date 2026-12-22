"""Mass and centre of mass. Run: freecad -c mass_v22.py < /dev/null
Custom volumes/centroids are measured from asm_v22.step; densities and purchased-part masses are ASSUMED."""
exec(open("/media/user/D/Robots/joltik-v2-mini-sumo/CAD/cad/solidcraft/assembly_v22/check_v22.py").read().split("def name")[0])
AXLE_Y, FRONT_CONTACT_Y = 72.04, -2.63
STEEL, W, AL, SIL, PETG = 7.85, 18.0, 2.70, 1.15, 1.27
custom = {0: STEEL, 1: PETG, 2: PETG, 3: STEEL, 4: STEEL, 5: STEEL, 6: STEEL, 7: STEEL, 8: PETG, 9: PETG, 10: AL, 11: AL,
          12: SIL, 13: SIL, 14: PETG, 15: PETG, 16: PETG, 17: PETG, 18: PETG}
ballast = {"floor plate": 90, "front block": 91, "shim L": 92, "shim R": 93}
items = []  # (label, grams, (x, y, z))
for i, rho in custom.items():
    s = asm[i]
    items.append(("custom", s.Volume * rho / 1000, s.CenterOfMass))
assumed = [  # label, grams, x, y, z
    ("motor L", 20, 33, 72, 9), ("motor R", 20, 65, 72, 9), ("battery", 40, 49, 41.6, 14), ("board assembled", 28, 49, 40, 29),
    ("front sensor L", 5, 32, 17, 12), ("front sensor R", 5, 66, 17, 12), ("side sensor L", 5, 5, 35, 12), ("side sensor R", 5, 93, 35, 12),
    ("line sensors", 2, 49, 9, 2), ("servo + gears + flags", 14, 49, 75, 37), ("screws, nuts", 15, 49, 45, 10), ("wires, connectors", 10, 49, 45, 20)]
items += [(n, g, V(x, y, z)) for n, g, x, y, z in assumed]


def summary(label, extra):
    it = items + extra
    m = sum(g for _, g, _ in it)
    c = V()
    for _, g, p in it:
        c += p * (g / m)
    front = m * (AXLE_Y - c.y) / (AXLE_Y - FRONT_CONTACT_Y)
    print("%-28s m=%.1f g  CoM x=%.1f y=%.1f z=%.1f  wheels %.0f g / front edge %.0f g" % (label, m, c.x, c.y, c.z, m - front, front))


print("custom %.1f g, assumed purchased %.1f g" % (sum(g for l, g, _ in items if l == "custom"), sum(g for l, g, _ in items if l != "custom")))
for n, i in ballast.items():
    s = asm[i]
    print("%-12s %.0f mm3  steel %.1f g  W %.1f g  CoM %.1f %.1f %.1f" % (n, s.Volume, s.Volume * STEEL / 1000, s.Volume * W / 1000, *s.CenterOfMass))
summary("no new ballast", [])
for label, rho in (("all new ballast, steel", STEEL), ("all new ballast, tungsten", W)):
    summary(label, [("b", asm[i].Volume * rho / 1000, asm[i].CenterOfMass) for i in ballast.values()])
summary("floor+block steel only", [("b", asm[i].Volume * STEEL / 1000, asm[i].CenterOfMass) for i in (90, 91)])
