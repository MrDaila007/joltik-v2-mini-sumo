import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]);mm=pcbnew.ToMM;F=pcbnew.FromMM
glob=b.GetDesignSettings().m_SolderMaskExpansion
pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        for L in (pcbnew.F_Cu,pcbnew.B_Cu):
            if p.IsOnLayer(L):
                m=p.GetLocalSolderMaskMargin(); m = glob if m is None else m
                pads.append((f.GetReference(),p.GetNumber(),p.GetNetname(),L,p.GetEffectiveShape(L),mm(m),p.GetBoundingBox()))
res=[]
for i in range(len(pads)):
    a=pads[i]
    for j in range(i+1,len(pads)):
        c=pads[j]
        if a[3]!=c[3] or (a[0]==c[0] and a[1]==c[1]): continue
        if a[2]==c[2] and a[2]!='': continue
        ba=a[6];bc=c[6]
        ba=pcbnew.BOX2I(ba.GetPosition(),ba.GetSize()); ba.Inflate(F(0.4))
        if not ba.Intersects(bc): continue
        lo,hi=0,F(0.5)
        if not a[4].Collide(c[4],hi): continue
        for _ in range(22):
            m=(lo+hi)//2
            if a[4].Collide(c[4],m): hi=m
            else: lo=m+1
        gap=mm(lo); web=gap-a[5]-c[5]
        res.append((round(web,3),round(gap,3),a[0],a[1],c[0],c[1],b.GetLayerName(a[3])))
res.sort()
print('global mask expansion',mm(glob),'pairs',len(res))
for r in res[:8]: print(r)
