import sys, collections
import gerbonara
from gerbonara import GerberFile
def area(pts):
    return abs(sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts))))/2
def stats(path):
    g = GerberFile.open(path); c = collections.Counter(); a = 0; small = 0; big = []; amall = 0
    for o in g.objects:
        c[type(o).__name__] += 1
        if type(o).__name__ == "Region":
            pts = [(x, y) for x, y in o.outline]
            ar = area(pts) * (25.4**2 if g.unit.name.startswith("I") else 1)
            a += ar
            (small if ar < 2.2 else None) is None or None
            if ar < 2.2: small += 1
            else: big.append(ar)
    return c, a, small, sorted(big, reverse=True)
if __name__ == "__main__":
    for p in sys.argv[1:]:
        c, a, small, big = stats(p)
        print(f"{p}\n  objs {dict(c)}\n  regions total area {a:.0f} mm2; regions <2.2 mm2 (teardrop-size): {small}; regions >=2.2 mm2: {len(big)} top areas {[round(x) for x in big[:6]]}")
