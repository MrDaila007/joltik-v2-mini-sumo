import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
for r in sys.argv[2:]:
  f=b.FindFootprintByReference(r); print(r,[(p.GetNumber(),p.GetNetname()) for p in f.Pads()])
