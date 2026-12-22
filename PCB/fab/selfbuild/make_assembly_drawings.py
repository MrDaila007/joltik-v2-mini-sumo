"""Hand-assembly drawings. Run from PCB/: python3 fab/selfbuild/make_assembly_drawings.py
Writes only work copies (fab/.work/selfbuild) and fab/selfbuild/assembly_*.pdf."""
import pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORK = ROOT / "fab/.work/selfbuild"
BOARDS = ("TA6586", "DRV8874")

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
    n = 0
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
        size = max(0.45, min(1.4, long / (len(ref) * 0.95), short * 0.75))
        t = pcbnew.PCB_TEXT(b)
        t.SetText(ref); t.SetLayer(layer); t.SetPosition(V((x0 + x1) // 2, (y0 + y1) // 2))
        t.SetTextSize(V(mm(size), mm(size))); t.SetTextThickness(mm(size * 0.16))
        t.SetTextAngle(pcbnew.EDA_ANGLE(90 if vert else 0, pcbnew.DEGREES_T))
        t.SetMirrored(back); b.Add(t); n += 1
        if f.IsDNP():
            line(layer, V(x0, y0), V(x1, y1), 0.15); line(layer, V(x0, y1), V(x1, y0), 0.15)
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
