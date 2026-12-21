import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=lambda v: round(pcbnew.ToMM(v),3)
box=(171,95,186,110)
for net in ('BAT_IN','BAT_SYS'):
    print('==',net)
    for t in b.GetTracks():
        if t.GetNetname()!=net: continue
        if t.GetClass()=='PCB_VIA':
            x,y=mm(t.GetX()),mm(t.GetY())
            if box[0]<=x<=box[2] and box[1]<=y<=box[3]: print(' via',(x,y),mm(t.GetWidth(pcbnew.F_Cu)),mm(t.GetDrillValue()))
        else:
            s=(mm(t.GetStart().x),mm(t.GetStart().y));e=(mm(t.GetEnd().x),mm(t.GetEnd().y))
            if any(box[0]<=p[0]<=box[2] and box[1]<=p[1]<=box[3] for p in (s,e)): print(' trk',b.GetLayerName(t.GetLayer()),s,e,mm(t.GetWidth()))
    for z in b.Zones():
        if z.GetNetname()==net: print(' zone',z.GetZoneName(),[b.GetLayerName(l) for l in z.GetLayerSet().Seq()])
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname()==net:
                x,y=mm(p.GetX()),mm(p.GetY())
                if box[0]<=x<=box[2] and box[1]<=y<=box[3]: print(' pad',f.GetReference(),p.GetNumber(),(x,y))
