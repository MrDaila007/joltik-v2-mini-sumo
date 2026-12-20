# Post-process kikit panel: drop board edges duplicated by the TB rail frame (KiCad flags them invalid_outline).
import re,sys
p=sys.argv[1]
s=open(p).read()
def line_re(a,b,c,d): return None
blocks=list(re.finditer(r'\t\(gr_line\n.*?\n\t\)\n',s,re.S))
def pts(b):
    m=re.search(r'\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)',b)
    return tuple(float(x) for x in m.groups())
out=s; rm=[]; rep=[]
for m in blocks:
    b=m.group(0)
    if 'Edge.Cuts' not in b: continue
    x1,y1,x2,y2=pts(b)
    if abs(y1-y2)<2e-5 and min(abs(y1),abs(y1-78.104))<2e-5:
        if abs(x2-x1)>79:  # frame line: split into end stubs
            rep.append((b,y1))
        elif abs(abs(x2-x1)-74)<0.1: rm.append(b)
print(len(rep),len(rm))
for b in rm: out=out.replace(b,'',1)
for b,y in rep:
    x1,y1,x2,y2=pts(b)
    lo,hi=min(x1,x2),max(x1,x2)
    def mk(a,c): return re.sub(r'\(start [-\d.]+ [-\d.]+\)\s*\(end [-\d.]+ [-\d.]+\)',f'(start {a} {y})\n\t\t(end {c} {y})',b,1)
    # stub lengths: board arcs start 3.0223 / end 77.0222 (A) ; B uses 2.9999/76.9998
    l,r=(3.0223,77.0222) if abs(y)<1 else (2.999899,76.9998)
    out=out.replace(b,mk(lo,l)+mk(r,hi),1)
open(p,'w').write(out)
