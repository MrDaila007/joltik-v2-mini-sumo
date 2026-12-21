import pcbnew,sys,re
b=pcbnew.LoadBoard(sys.argv[1]); mm=1e6
refs=[]
for f in b.GetFootprints():
  r=f.GetReference(); refs.append(r)
  if r in sys.argv[2:] or not f.Reference().IsVisible():
    print(r,f.GetValue(),f.GetFPIDAsString(),"refvisible",f.Reference().IsVisible(),"layer",b.GetLayerName(f.Reference().GetLayer()),"h",f.Reference().GetTextHeight()/mm,f.GetPosition().x/mm,f.GetPosition().y/mm, "DNP" if f.IsDNP() else "", "nobom" if f.GetAttributes()&pcbnew.FP_EXCLUDE_FROM_BOM else "")
def k(r): m=re.match(r'([A-Z]+)(\d+)',r); return (m[1],int(m[2])) if m else (r,0)
for pre in sorted(set(k(r)[0] for r in refs)):
  ns=sorted(k(r)[1] for r in refs if k(r)[0]==pre)
  miss=[n for n in range(1,ns[-1]+1) if n not in ns]
  if miss: print("gap",pre,miss)
