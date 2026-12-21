import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=1e6
for d in b.GetDrawings():
  if d.GetLayer()==pcbnew.Edge_Cuts:
    s,e=d.GetStart(),d.GetEnd()
    x1,y1,x2,y2=s.x/mm,s.y/mm,e.x/mm,e.y/mm
    if (min(y1,y2)<2 and max(y1,y2)>-6 and (abs(y1-y2)<1e-3)) or (abs(y1-y2)<1e-3 and 36<y1<42) or (abs(y1-y2)<1e-3 and y1>75) or (abs(x1-x2)<1e-3):
       if abs(x1-x2)<1e-3 and abs(y1-y2)<4 : continue
       print(round(x1,3),round(y1,3),round(x2,3),round(y2,3))
