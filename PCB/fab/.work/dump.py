import pcbnew,sys,json
b=pcbnew.LoadBoard(sys.argv[1])
out=[]
for f in b.GetFootprints():
    a=f.GetAttributes()
    out.append(dict(ref=f.GetReference(),val=f.GetValue(),fp=str(f.GetFPID().GetLibItemName()),props={k:str(v) for k,v in f.GetFieldsText().items()} if hasattr(f,'GetFieldsText') else {}, dnp=f.IsDNP(), smd=bool(a&pcbnew.FP_SMD), tht=bool(a&pcbnew.FP_THROUGH_HOLE), nobom=bool(a&pcbnew.FP_EXCLUDE_FROM_BOM), nopos=bool(a&pcbnew.FP_EXCLUDE_FROM_POS_FILES), side='B' if f.GetLayer()==pcbnew.B_Cu else 'F', x=pcbnew.ToMM(f.GetX()),y=pcbnew.ToMM(f.GetY()),rot=f.GetOrientationDegrees()))
json.dump(out,open(sys.argv[2],'w'),indent=1)
print(len(out))
