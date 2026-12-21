import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=1e6
print("EDGE items between y 37..41 and others misc")
for d in b.GetDrawings():
  if d.GetLayer()==pcbnew.Edge_Cuts:
    s,e=d.GetStart(),d.GetEnd(); y1,y2=s.y/mm,e.y/mm
    if 36.5<min(y1,y2)<41 or 36.5<max(y1,y2)<41.5: print(d.GetShapeStr(),round(s.x/mm,3),round(y1,3),round(e.x/mm,3),round(y2,3))
print("other-layer drawings near gap:")
for d in b.GetDrawings():
  if d.GetLayer()!=pcbnew.Edge_Cuts:
    p=d.GetPosition()
    if 37<p.y/mm<41: print(b.GetLayerName(d.GetLayer()),d.GetClass(),p.x/mm,p.y/mm)
for f in b.GetFootprints():
  y=f.GetPosition().y/mm
  if 36<y<42 or y<-0.5 or y>78: print(f.GetReference(),f.GetFPIDAsString(),f.GetPosition().x/mm,y)
