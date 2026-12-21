import pcbnew,sys,collections
b=pcbnew.LoadBoard(sys.argv[1]); mm=1e6
bb=b.GetBoardEdgesBoundingBox(); print("bbox",bb.GetX()/mm,bb.GetY()/mm,bb.GetWidth()/mm,bb.GetHeight()/mm)
print("layers",b.GetCopperLayerCount())
print("tracks",collections.Counter((round(t.GetWidth()/mm,3)) for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T))
print("vias",collections.Counter((round(t.GetWidth(pcbnew.F_Cu)/mm,2),round(t.GetDrill()/mm,2)) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T))
print("fp",len(b.GetFootprints()))
holes=collections.Counter()
for f in b.GetFootprints():
  for p in f.Pads():
    if p.GetDrillSize().x>0: holes[(round(p.GetDrillSize().x/mm,2),round(p.GetDrillSize().y/mm,2),str(p.GetAttribute()))]+=1
print("pad holes",holes)
for f in b.GetFootprints():
  n=f.GetFPIDAsString()
  if 'Fiducial' in n or 'Mounting' in n or 'Tool' in n: print(f.GetReference(),n,f.GetPosition().x/mm,f.GetPosition().y/mm,[(p.GetSize().x/mm,p.GetDrillSize().x/mm) for p in f.Pads()])
