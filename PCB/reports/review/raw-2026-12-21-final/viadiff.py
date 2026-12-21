import pcbnew,sys
def vias(path):
    b=pcbnew.LoadBoard(path); mm=lambda v: round(pcbnew.ToMM(v),3)
    return {(mm(t.GetX()),mm(t.GetY()),t.GetNetname(),mm(t.GetDrillValue())) for t in b.GetTracks() if t.GetClass()=='PCB_VIA'}
a,c=vias(sys.argv[1]),vias(sys.argv[2])
print('old',len(a),'new',len(c)); print('added',sorted(c-a)); print('removed',sorted(a-c))
