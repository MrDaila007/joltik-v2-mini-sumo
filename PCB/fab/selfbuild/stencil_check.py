"""Paste-layer facts from the exported Gerber zips. Run from PCB/: python3 fab/selfbuild/stencil_check.py"""
import io, pathlib, re, zipfile

def aperture_size(shape, p):
    if shape in ("R", "O"):
        return p[0], p[1]
    if shape == "C":
        return p[0], p[0]
    if shape == "RoundRect":  # radius, then 4 corner x,y
        r, c = p[0], p[1:9]
        return (max(c[0::2]) - min(c[0::2]) + 2 * r, max(c[1::2]) - min(c[1::2]) + 2 * r)
    raise ValueError("unknown aperture " + shape)

def parse(text):
    """-> list of (ref, x, y, w, h) in mm, one per paste opening (flash or region)."""
    assert "%FSLAX46Y46*%" in text and "%MOMM*%" in text
    apert, cur, ref, region, pts, out, x, y = {}, None, "?", False, [], [], 0.0, 0.0
    for line in text.splitlines():
        if m := re.match(r"%ADD(\d+)([A-Za-z]+),([^*]+)\*%", line):
            apert[m[1]] = aperture_size(m[2], [float(v) for v in m[3].split("X")])
        elif m := re.match(r"%TO\.C,([^*]+)\*%", line):
            ref = m[1]
        elif m := re.match(r"D(\d\d+)\*", line):
            cur = m[1]
        elif line == "G36*":
            region, pts = True, []
        elif line == "G37*":
            region = False
            xs, ys = zip(*pts)
            out.append((ref, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)))
        elif m := re.match(r"(?:G0[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0([123])\*", line):
            x = int(m[1]) / 1e6 if m[1] else x
            y = int(m[2]) / 1e6 if m[2] else y
            if region:
                pts.append((x, y))
            elif m[3] == "3":
                out.append((ref, x, y, *apert[cur]))
            else:
                assert m[3] == "2", "drawn (D01) paste stroke not handled: " + line
    return out

def bbox(o):
    return (max(x + w / 2 for _, x, y, w, h in o) - min(x - w / 2 for _, x, y, w, h in o),
            max(y + h / 2 for _, x, y, w, h in o) - min(y - h / 2 for _, x, y, w, h in o))

assert parse("%FSLAX46Y46*%\n%MOMM*%\n%ADD10R,1.0X2.0*%\nD10*\nX1000000Y0D03*\n") == [("?", 1.0, 0.0, 1.0, 2.0)]

fab = pathlib.Path(__file__).resolve().parents[1]
zips = [fab / "quote/MiniSumo_panel_gerber_drill.zip",
        *sorted(fab.glob("quote_split/*/MiniSumo_*_gerber_drill.zip"))]
for zp in zips:
    with zipfile.ZipFile(zp) as z:
        for n in sorted(z.namelist()):
            if "Paste" not in n:
                continue
            side = "bottom" if n.endswith(".gbp") else "top"
            o = parse(z.read(n).decode())
            assert o, n + " is empty"
            w, h = bbox(o)
            print(f"\n{zp.name} {side}: {len(o)} apertures, {len({r for r, *_ in o})} parts, paste bbox {w:.1f} x {h:.1f} mm")
            big = {}
            for r, _, _, pw, ph in o:
                if pw * ph >= 3.0:
                    big.setdefault(r, []).append(f"{pw:.2f}x{ph:.2f}")
            print("  >=3 mm2:", {r: v for r, v in sorted(big.items())})
            for r in sorted({r for r, *_ in o if r.startswith("U")}):
                s = [(pw, ph) for rr, _, _, pw, ph in o if rr == r]
                print(f"  {r}: {len(s)} openings, narrowest {min(min(a) for a in s):.2f} mm")
