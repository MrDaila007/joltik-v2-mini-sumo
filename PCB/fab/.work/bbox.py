import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); bb=b.GetBoardEdgesBoundingBox()
print('edge bbox mm',pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()),pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight()))
o=b.GetDesignSettings().GetAuxOrigin(); print('aux',pcbnew.ToMM(o.x),pcbnew.ToMM(o.y))
