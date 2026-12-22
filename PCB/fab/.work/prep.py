# usage (host python): prep.py src.kicad_pcb dstdir -- export work copy: revision 2.2, stackup colours, aux origin at outline lower-left
import sys,re,shutil,pathlib,subprocess
src,dst=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]); dst.mkdir(parents=True,exist_ok=True)
for e in (".kicad_pro",".kicad_dru"):
    if src.with_suffix(e).exists(): shutil.copy(src.with_suffix(e),dst)
s=src.read_text()
block=(pathlib.Path(__file__).parent/"stackup_block.txt").read_text()
for name,col in (("F.SilkS","White"),("F.Mask","Green"),("B.Mask","Green"),("B.SilkS","White")):
    block,n=re.subn(r'(\(layer "%s" \(type "[^"]+"\))'%name,r'\1 (color "%s")'%col,block); assert n==1
if "(stackup" in s: s,n=re.subn(r'\t\t\(stackup\n.*?\n\t\t\)\n',lambda m:block,s,count=1,flags=re.S)
else: s,n=re.subn(r'\(setup\n',lambda m:"(setup\n"+block,s,count=1)
assert n==1
if "(title_block" not in s: s=s.replace('\t(layers\n','\t(title_block\n\t\t(rev "2.2")\n\t)\n\t(layers\n',1)
# aux origin = lower-left of the Edge.Cuts centreline
pts=[]
for m in re.finditer(r'\t\(gr_(?:line|arc)\n.*?\n\t\)\n',s,re.S):
    if '"Edge.Cuts"' in m[0]: pts+=[(float(x),float(y)) for x,y in re.findall(r'\((?:start|mid|end) (\S+) (\S+)\)',m[0])]
o="(aux_axis_origin %g %g)"%(round(min(p[0] for p in pts),4),round(max(p[1] for p in pts),4))
s,n=re.subn(r'\(aux_axis_origin [^)]*\)',o,s)
if not n: s=s.replace("(setup\n","(setup\n\t\t"+o+"\n",1)
(dst/src.name).write_text(s); print(src.name,o)
