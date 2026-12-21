import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]); mm=1e6
hs=[]
for f in b.GetFootprints():
  for p in f.Pads():
    if p.GetDrillSize().x>0: hs.append((p.GetPosition().x/mm,p.GetPosition().y/mm,p.GetDrillSize().x/mm,f.GetReference(),str(p.GetAttribute())))
bites=[h for h in hs if abs(h[2]-0.5)<0.15 or abs(h[2]-0.6)<0.01]
print("bite-like",len(bites),sorted(set(h[2] for h in hs)))
# min hole-to-hole edge gap
best=[]
for i,a in enumerate(hs):
  for c in hs[i+1:]:
    d=math.hypot(a[0]-c[0],a[1]-c[1])-a[2]/2-c[2]/2
    if d<0.6: best.append((round(d,3),a,c))
best.sort(); print("min hole gaps",best[:6], len(best))
# edge cuts
for d in b.GetDrawings():
  if d.GetLayer()==pcbnew.Edge_Cuts: pass
import collections
print(collections.Counter(d.GetShapeStr() for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts))
for p in [x for x in hs if x[2]==2.0 or x[2]==2.5]: print("tool",p)
