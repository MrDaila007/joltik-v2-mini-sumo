import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
def mm(v): return round(pcbnew.ToMM(v),3)
for r in ('R4','R5','R6','C15','C33','U18','C14','U19','D1','D101'):
    f=b.FindFootprintByReference(r)
    if not f: print(r,'missing'); continue
    print(r,f.GetValue(),f.GetFPID().GetLibItemName(),mm(f.GetX()),mm(f.GetY()),'layer',b.GetLayerName(f.GetLayer()),'DNP' if f.IsDNP() else '')
    for p in f.Pads():
        print('   pad',p.GetNumber(),p.GetNetname(),(mm(p.GetX()),mm(p.GetY())),(mm(p.GetSizeX()),mm(p.GetSizeY())))
for net in sys.argv[2:]:
    print('== net',net)
    for t in b.GetTracks():
        if t.GetNetname()==net:
            if t.GetClass()=='PCB_VIA': print(' via',(mm(t.GetX()),mm(t.GetY())),mm(t.GetWidth(pcbnew.F_Cu)),mm(t.GetDrillValue()))
            else: print(' trk',b.GetLayerName(t.GetLayer()),(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y)),mm(t.GetWidth()))
