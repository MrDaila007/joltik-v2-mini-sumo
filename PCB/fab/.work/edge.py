import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); xs=[];ys=[]
for d in b.GetDrawings():
    if d.GetLayer()==pcbnew.Edge_Cuts:
        bb=d.GetBoundingBox(); w=d.GetWidth()/2
        for p in (d.GetStart(),d.GetEnd()): xs.append(p.x); ys.append(p.y)
print('centerline mm x',min(xs)/1e6,max(xs)/1e6,'y',min(ys)/1e6,max(ys)/1e6, len(xs)//2,'segs')
