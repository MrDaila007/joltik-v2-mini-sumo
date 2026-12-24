"""Hand-assembly drawings. Run from PCB/: python3 fab/selfbuild/make_assembly_drawings.py
Writes only work copies (fab/.work/selfbuild) and fab/selfbuild/assembly_*.pdf."""
import pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK = ROOT / "fab/.work/selfbuild"
BOARDS = ("TA6586", "DRV8874")
# power-switch area is too crowded to label in place: shown enlarged below the board
SWITCH = ("Q2", "R31", "R32", "R33", "C41")  # C40 sits away from the switch and is labelled in place

def detail(b, box, line, text, mm, k=1.8):
    import pcbnew
    parts = [f for f in b.GetFootprints() if f.GetReference() in SWITCH]
    assert len(parts) == len(SWITCH), [f.GetReference() for f in parts]
    rects = [p.GetBoundingBox() for f in parts for p in f.Pads()]
    x0, x1 = min(r.GetLeft() for r in rects), max(r.GetRight() for r in rects)
    y0 = min(r.GetTop() for r in rects)
    ax, ay = min(x0, box.GetRight() - int(k * (x1 - x0))), box.GetBottom() + mm(4.5)
    at = lambda x, y: (ax + int(k * (x - x0)), ay + int(k * (y - y0)))
    for f in parts:
        pads = []
        for p in f.Pads():
            r = p.GetBoundingBox()
            (l, t), (rr, bt) = at(r.GetLeft(), r.GetTop()), at(r.GetRight(), r.GetBottom())
            pads.append((l, t, rr, bt))
            c = [pcbnew.VECTOR2I(*v) for v in ((l, t), (rr, t), (rr, bt), (l, bt))]
            for i in range(4):
                line(pcbnew.B_Fab, c[i], c[(i + 1) % 4], 0.05)
            if f.GetReference() == "Q2" and p.GetNumber() == "1":
                s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT)
                s.SetStart(c[0]); s.SetEnd(c[2]); s.SetLayer(pcbnew.B_Fab); s.SetFilled(True); b.Add(s)
        l, t = min(v[0] for v in pads), min(v[1] for v in pads)
        rr, bt = max(v[2] for v in pads), max(v[3] for v in pads)
        passive = f.GetReference() != "Q2"
        text(pcbnew.B_Fab, f"{f.GetReference()} {f.GetValue().split()[0]}", (l + rr) // 2, (t + bt) // 2,
             0.7 if passive else 0.9, passive and bt - t > rr - l, True)
    text(pcbnew.B_Fab, "Switch parts, enlarged:", ax - mm(11), ay + mm(2), 0.9, False, True)


def annotate(src, dst, stats):
    import pcbnew
    b = pcbnew.LoadBoard(src)
    V, mm = pcbnew.VECTOR2I, pcbnew.FromMM
    fab = {False: pcbnew.F_Fab, True: pcbnew.B_Fab}
    silk = (pcbnew.F_SilkS, pcbnew.B_SilkS)
    old = list(b.GetDrawings())
    for d in old:  # loose silk/fab text would cross the references
        if d.GetClass() == "PCB_TEXT" and d.GetLayer() in silk + tuple(fab.values()):
            b.Remove(d)
    def line(layer, a, z, w=0.08):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(a); s.SetEnd(z); s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
    def text(layer, s, x, y, size, vert, back):
        t = pcbnew.PCB_TEXT(b)
        t.SetText(s); t.SetLayer(layer); t.SetPosition(V(x, y))
        t.SetTextSize(V(mm(size), mm(size))); t.SetTextThickness(mm(size * 0.16))
        t.SetTextAngle(pcbnew.EDA_ANGLE(90 if vert else 0, pcbnew.DEGREES_T))
        t.SetMirrored(back); b.Add(t)
    n, passives = 0, []
    # through-holes block labels on the bottom view too
    taken = [(r.GetLeft(), r.GetTop(), r.GetRight(), r.GetBottom())
             for f in b.GetFootprints() for p in f.Pads() if p.HasHole() for r in [p.GetBoundingBox()]]
    for f in b.GetFootprints():
        ref, back = f.GetReference(), f.IsFlipped()
        layer = fab[back]
        for t in list(f.GetFields()):
            t.SetVisible(False)
        for g in list(f.GraphicalItems()):
            if g.GetClass() == "PCB_TEXT" and g.GetLayer() in silk + tuple(fab.values()):
                if g.GetText() not in ("+", "-"):
                    f.Remove(g)
        pads = list(f.Pads())
        if not pads or ref.startswith(("Hole", "REF", "LOGO", "G*", "kibuzzard")):
            continue
        polar = not ref.startswith(("R", "L", "KEY", "TP", "JP")) and (
            not ref.startswith("C") or "CP_" in f.GetFPIDAsString())
        boxes = []
        for p in pads:
            r = p.GetBoundingBox(); boxes.append(r)
            c = [V(r.GetLeft(), r.GetTop()), V(r.GetRight(), r.GetTop()),
                 V(r.GetRight(), r.GetBottom()), V(r.GetLeft(), r.GetBottom())]
            for i in range(4):
                line(layer, c[i], c[(i + 1) % 4], 0.05)
            if polar and p.GetNumber() == "1" and not p.HasHole():  # SMD pin 1 / cathode / plus
                s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT)
                s.SetStart(c[0]); s.SetEnd(c[2]); s.SetLayer(layer); s.SetFilled(True); b.Add(s)
        x0, x1 = min(r.GetLeft() for r in boxes), max(r.GetRight() for r in boxes)
        y0, y1 = min(r.GetTop() for r in boxes), max(r.GetBottom() for r in boxes)
        w, h = pcbnew.ToMM(x1 - x0), pcbnew.ToMM(y1 - y0)
        vert = h > w
        long, short = max(w, h), min(w, h)
        m = re.match(r"[CR]_(\d{4})_", str(f.GetFPID().GetLibItemName()))
        if ref in SWITCH:
            pass  # labelled in the enlarged detail
        elif back and m:  # small hand-soldered passive: label beside it, placed after all pads are known
            passives.append((f"{ref} {m[1]}", (x0, y0, x1, y1)))
        else:
            size = max(0.4, min(1.4, long / (len(ref) * 0.95), short * 0.75))
            text(layer, ref, (x0 + x1) // 2, (y0 + y1) // 2, size, vert, back)
        n += 1
        if back:
            taken.append((x0, y0, x1, y1))
        if f.IsDNP():
            line(layer, V(x0, y0), V(x1, y1), 0.15); line(layer, V(x0, y1), V(x1, y0), 0.15)
    box = b.GetBoardEdgesBoundingBox()
    detail(b, box, line, text, mm)
    for label, (x0, y0, x1, y1) in passives:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        w, h = mm(len(label) * size * 0.9), mm(size * 1.2)
        for gap, vert, side in ((g, v, d) for g in (0.2, 0.7, 1.4, 2.4, 3.6) for v in (False, True) for d in range(4)):
            tw, th = (h, w) if vert else (w, h)
            x, y = ((x1 + mm(gap) + tw // 2, cy), (x0 - mm(gap) - tw // 2, cy),
                    (cx, y0 - mm(gap) - th // 2), (cx, y1 + mm(gap) + th // 2))[side]
            r = (x - tw // 2, y - th // 2, x + tw // 2, y + th // 2)
            inside = box.GetLeft() < r[0] and r[2] < box.GetRight() and box.GetTop() < r[1] and r[3] < box.GetBottom()
            if inside and not any(r[0] < o[2] and o[0] < r[2] and r[1] < o[3] and o[1] < r[3] for o in taken):
                break
        else:
            raise SystemExit(f"no free spot for label {label}")
        taken.append(r)
        text(pcbnew.B_Fab, label, x, y, size, vert, True)
        if gap > 0.5:
            line(pcbnew.B_Fab, V(cx, cy), V(x, y), 0.04)
    refs = {f.GetReference() for f in b.GetFootprints()}
    assert {"R16", "R34", "J_SERVO1", "J_SERVO2"} <= refs
    for back in (False, True):  # GP9 fit rule, above the board on both views
        for k, s in enumerate((
                "GP9: fit ONE build, never both.",
                "SERVO (default fw): fit R34, J_SERVO1, J_SERVO2; R16 OPEN.",
                "CENTRE SENSOR: fit R16; R34, J_SERVO1, J_SERVO2 OPEN.",
                "Sensor fw: #define GP9_CENTRE_SENSOR / make GP9=sensor")):
            text(fab[back], s, box.Centre().x, box.GetTop() - mm(6.5 - 1.5 * k), 0.9, False, back)
    for i, (back, text) in enumerate((
            (True, "Rev 2.2 BOTTOM (mirrored view): hand solder. Label = reference + package. Cross = DNP. Filled pad = pin 1 / cathode / plus."),
            (False, "Rev 2.2 TOP: JLCPCB places SMD except C11, C13 and DRV8874 U6, U7 (hand)."))):
        t = pcbnew.PCB_TEXT(b)
        t.SetText(f"{stats}: {text}"); t.SetLayer(fab[back]); t.SetMirrored(back)
        t.SetPosition(V(box.Centre().x, box.GetBottom() + mm(2.5)))
        t.SetTextSize(V(mm(0.9), mm(0.9))); t.SetTextThickness(mm(0.14)); b.Add(t)
    pcbnew.SaveBoard(dst, b)
    print(stats, n, "references drawn")
    assert n > 40

if len(sys.argv) > 1:
    annotate(*sys.argv[1:])
else:
    WORK.mkdir(parents=True, exist_ok=True)
    for name in BOARDS:
        src = WORK / f"MiniSumo_{name}.kicad_pcb"
        for ext in ("kicad_pcb", "kicad_pro"):
            shutil.copy(ROOT / f"boards/{name}/MiniSumo_{name}.{ext}", WORK)
        dst = WORK / f"draw_{name}.kicad_pcb"
        subprocess.run(["flatpak", "run", "--command=python3", "org.kicad.KiCad",
                        str(pathlib.Path(__file__).resolve()), str(src), str(dst), name], check=True)
        for side, layers, extra in (("top", "F.Fab,F.SilkS,Edge.Cuts", []),
                                    ("bottom", "B.Fab,B.SilkS,Edge.Cuts", ["-m"])):
            out = ROOT / f"fab/selfbuild/assembly_{name}_{side}.pdf"
            subprocess.run([str(ROOT / "tools/bin/kicad-cli"), "pcb", "export", "pdf", "--mode-single",
                            "--scale", "3", "--black-and-white", *extra, "-l", layers,
                            "-o", str(out), str(dst)], check=True)
