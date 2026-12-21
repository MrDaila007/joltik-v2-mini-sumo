import pcbnew,sys,re
b=pcbnew.LoadBoard(sys.argv[1]); mm=1e6
for f in b.GetFootprints():
  r=f.GetReference()
  if re.match(r'(U|Q|L|D|XT|J|JP|SW|KEY|LED)\d',r) and r not in("U20","U21","U22","U23"):
    ps=list(f.Pads()); xs=sorted(set(round(p.GetPosition().y/mm,2) for p in ps))
    print(r,f.GetValue(),f.GetFPIDAsString(),len(ps),"pads", f.GetLayerName() if hasattr(f,'GetLayerName') else b.GetLayerName(f.GetLayer()))
