import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=1e6
for d in b.GetDrawings():
  if d.GetLayer()==pcbnew.Edge_Cuts:
    s,e=d.GetStart(),d.GetEnd(); y1,y2=s.y/mm,e.y/mm
    if min(y1,y2)>=37.9 and max(y1,y2)<=40.2 and abs(s.x-e.x)<1000: print("V",round(s.x/mm,3),round(y1,3),round(y2,3))
    if min(y1,y2)>=37.9 and max(y1,y2)<=40.2 and abs(s.x-e.x)>1000: print("H",round(s.x/mm,3),round(e.x/mm,3),round(y1,3))
