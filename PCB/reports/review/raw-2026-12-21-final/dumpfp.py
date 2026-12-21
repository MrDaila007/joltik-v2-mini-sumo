import pcbnew,sys,json
b=pcbnew.LoadBoard(sys.argv[1]);mm=pcbnew.ToMM
out=[]
for f in b.GetFootprints():
    def fld(n):
        try: return f.GetFieldText(n)
        except KeyError: return ''
    out.append(dict(ref=f.GetReference(),value=f.GetValue(),fp=str(f.GetFPID().GetLibItemName()),x=mm(f.GetX()),y=mm(f.GetY()),side='B' if f.GetLayer()==pcbnew.B_Cu else 'F',rot=f.GetOrientationDegrees(),smd=bool(f.GetAttributes()&pcbnew.FP_SMD),tht=bool(f.GetAttributes()&pcbnew.FP_THROUGH_HOLE),dnp=f.IsDNP(),nobom=f.IsExcludedFromBOM(),nopos=f.IsExcludedFromPosFiles(),lcsc=fld('LCSC'),mpn=fld('MPN'),mfr=fld('Manufacturer'),lcsc2=fld('LCSC Part #')))
json.dump(out,open(sys.argv[2],'w'))
print(len(out))
