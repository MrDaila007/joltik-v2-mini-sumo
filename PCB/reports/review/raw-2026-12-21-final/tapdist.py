import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM
def seg(t): 
    s,e=t.GetStart(),t.GetEnd(); return s,e
def isin(t,box):
    ps=[t.GetPosition()] if t.GetClass()=='PCB_VIA' else [t.GetStart(),t.GetEnd()]
    return any(box[0]<=mm(p.x)<=box[2] and box[1]<=mm(p.y)<=box[3] for p in ps)
# tap items: those in tap box; load items: other same-net in wider box, excluding tap ones
def mindist(A,B):
    best=9e9
    for a in A:
        for c in B:
            if not (set(a.GetLayerSet().Seq()) & set(c.GetLayerSet().Seq())): continue
            sa=a.GetEffectiveShape(); sc=c.GetEffectiveShape()
            # binary search clearance via Collide
            lo,hi=0,pcbnew.FromMM(5)
            if not sa.Collide(sc,hi): continue
            for _ in range(25):
                m=(lo+hi)//2
                if sa.Collide(sc,m): hi=m
                else: lo=m+1
            best=min(best,lo)
    return mm(best)
tracks=list(b.GetTracks())
def sel(net): return [t for t in tracks if t.GetNetname()==net]
# BAT_IN tap = comp0 + stub (bbox x172.5..183.2 y98..104, excluding load path): identify by connectivity seed
import itertools
def comp(net,seed):
    items=sel(net); S=[seed]; seen={id(seed)}
    while S:
        a=S.pop()
        for c in items:
            if id(c) in seen: continue
            if not (set(a.GetLayerSet().Seq()) & set(c.GetLayerSet().Seq())): continue
            if a.GetEffectiveShape().Collide(c.GetEffectiveShape(),0): seen.add(id(c)); S.append(c)
    return [c for c in items if id(c) in seen]
def find(net,x,y):
    for t in sel(net):
        if t.GetClass()!='PCB_VIA':
            for p in (t.GetStart(),t.GetEnd()):
                if abs(mm(p.x)-x)<0.01 and abs(mm(p.y)-y)<0.01: return t
for net,seed in (('BAT_IN',(173.54,104.0)),('BAT_SYS',(179.46,104.0))):
    s=find(net,*seed)
    # tap component: grow only through tracks, but exclude load path: grow through shape overlap
    tap=comp(net,s)
    print(net,'tap-grown component size (overlap based):',len(tap),'(if includes load trunk, tap touches load copper)')
    tapx=[mm(p.x) for t in tap for p in ([t.GetPosition()] if t.GetClass()=='PCB_VIA' else [t.GetStart(),t.GetEnd()])]
    print('  bbox x',min(tapx),max(tapx))
print('--- min distance tap vs load copper (same net, same layer), tap = items with all points y<=103.4 in x172.4..184')
for net in ('BAT_IN','BAT_SYS'):
    items=sel(net)
    def pp(t): return [t.GetPosition()] if t.GetClass()=='PCB_VIA' else [t.GetStart(),t.GetEnd()]
    tap=[t for t in items if all(172.4<=mm(p.x)<=184 and 97.5<=mm(p.y)<=103.4 for p in pp(t)) ] if net=='BAT_IN' else [t for t in items if all(179.4<=mm(p.x)<=184 and 100<=mm(p.y)<=103.4 for p in pp(t))]
    stub=[t for t in items if t.GetClass()!='PCB_VIA' and any(abs(mm(p.y)-104.0)<0.01 and abs(mm(p.x)-(173.54 if net=='BAT_IN' else 179.46))<0.01 for p in pp(t))]
    ids={id(t) for t in tap}|{id(t) for t in stub}
    load=[t for t in items if id(t) not in ids and any(100<=mm(p.y)<=112 and 165<=mm(p.x)<=186 for p in pp(t))]
    print(net,'tap items',len(tap),'load items near',len(load),'min dist mm',mindist(tap,load))
