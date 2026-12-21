import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=lambda v: round(pcbnew.ToMM(v),3)
for net in sys.argv[2:]:
    items=[]  # (kind,obj,layers,points)
    for t in b.GetTracks():
        if t.GetNetname()!=net: continue
        if t.GetClass()=='PCB_VIA': items.append(('via',t))
        else: items.append(('trk',t))
    n=len(items); par=list(range(n))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    def pts(it):
        k,t=it
        return [t.GetPosition()] if k=='via' else [t.GetStart(),t.GetEnd()]
    def lay(it):
        k,t=it
        return set(range(0,64)) if k=='via' else {t.GetLayer()}
    def touch(a,c):
        la,lc=lay(a),lay(c)
        if not la&lc: return False
        ka,ta=a;kc,tc=c
        tol=pcbnew.FromMM(0.02)
        for p in pts(a):
            for q in pts(c):
                if abs(p.x-q.x)<=tol and abs(p.y-q.y)<=tol: return True
        # endpoint on track body
        for (x,y) in ((a,c),(c,a)):
            if x[0]=='trk' or True:
                pass
        return False
    for i in range(n):
        for j in range(i+1,n):
            if touch(items[i],items[j]): par[f(i)]=f(j)
    comps={}
    for i in range(n): comps.setdefault(f(i),[]).append(i)
    print('==',net,len(comps),'track/via components')
    # pads
    pads=[(fp.GetReference(),p) for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname()==net]
    for ci,(root,idx) in enumerate(comps.items()):
        ps=set()
        for i in idx:
            k,t=items[i]
            for r,p in pads:
                for q in pts(items[i]):
                    for l in lay(items[i]):
                        if p.IsOnLayer(l) and p.HitTest(q,pcbnew.FromMM(0.01)): ps.add((r,p.GetNumber()))
        xs=[mm(q.x) for i in idx for q in pts(items[i])]; ys=[mm(q.y) for i in idx for q in pts(items[i])]
        nv=sum(1 for i in idx if items[i][0]=='via')
        print(f' comp{ci}: {len(idx)} items vias={nv} bbox x{min(xs)}..{max(xs)} y{min(ys)}..{max(ys)} pads={sorted(ps)}')
