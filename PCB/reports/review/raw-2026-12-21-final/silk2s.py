import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]);mm=pcbnew.ToMM
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and '2S' in d.GetText():
        bb=d.GetBoundingBox(); print('text bbox x',mm(bb.GetX()),mm(bb.GetRight()),'y',mm(bb.GetY()),mm(bb.GetBottom()),b.GetLayerName(d.GetLayer()))
