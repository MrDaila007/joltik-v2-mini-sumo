import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=1e6
pads=[(f,p) for f in b.GetFootprints() for p in f.Pads()]
res=[]
for L in (pcbnew.F_Cu,pcbnew.B_Cu):
  ps=[(f,p) for f,p in pads if p.IsOnLayer(L) and p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH]
  for i,(f1,p1) in enumerate(ps):
    bb1=p1.GetBoundingBox(); bb1.Inflate(int(0.6*mm))
    for f2,p2 in ps[i+1:]:
      if f1 is f2 and p1.GetNumber()==p2.GetNumber(): continue
      if not bb1.Intersects(p2.GetBoundingBox()): continue
      if p1.GetNetCode()==p2.GetNetCode() and p1.GetNetCode()!=0: continue
      m=p1.GetSolderMaskExpansion(L)+p2.GetSolderMaskExpansion(L)
      s1,s2=p1.GetEffectiveShape(L),p2.GetEffectiveShape(L)
      lo,hi=0,int(0.6*mm)
      if not s1.Collide(s2,hi): continue
      for _ in range(25):
        mid=(lo+hi)//2
        if s1.Collide(s2,mid): hi=mid
        else: lo=mid
      gap=hi/mm; web=gap-m/mm
      res.append((round(web,3),round(gap,3),f1.GetReference()+"."+p1.GetNumber(),f2.GetReference()+"."+p2.GetNumber(),b.GetLayerName(L)))
res.sort()
print("pairs<0.25 web:",sum(1 for r in res if r[0]<0.25))
for r in res[:25]: print(r)
