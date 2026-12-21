import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=lambda v: round(pcbnew.ToMM(v),3)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD: continue
        if p.GetSizeX()<pcbnew.FromMM(1.5) or p.GetSizeY()<pcbnew.FromMM(1.5): continue
        vs=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and p.HitTest(t.GetPosition())]
        if vs: print(f.GetReference(),p.GetNumber(),p.GetNetname(),'vias in pad',len(vs),'drill',mm(vs[0].GetDrill()))
