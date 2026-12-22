# Scratch study (FreeCAD 0.19): charger-port redesign options. Run: freecadcmd charger_port_options.py
# Reads only; writes port_*.step, port_*.stl-like triangles (tris.json) next to this file.
import FreeCAD, Part, json, os
from FreeCAD import Vector as V
R='/media/user/D/Robots/joltik-v2-mini-sumo/'
OUT=R+'CAD/cad/solidcraft/_plan_v22/charger_port/'
s=Part.read(R+'PCB/.work/cadrev/orig.step').Solids
base=[x for x in s if abs(x.BoundBox.XLength-98)<.1 and abs(x.BoundBox.ZLength-3)<.1][0].BoundBox
O=V(base.XMin,base.YMin,base.ZMin)
def loc(x):
    m=x.copy(); m.translate(V(-O.x,-O.y,-O.z)); return m
S=[loc(x) for x in s]
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(x,y,d,z0=15,z1=30): return Part.makeCylinder(d/2.,z1-z0,V(x,y,z0))
P=S[127]
# A: trim arm tips
A=P.cut(box(0,99,0,59.4,0,60))
# B: rear block only (rear bar front face Y 81.21)
B=P.cut(box(0,99,0,81.2,0,60))
# C: arms start Y 61.3, inset 1 mm, new ears with M3 + nut pocket
C=P.cut(box(0,99,0,61.3,0,60))
for x in (23.5,74.5):
    pad=cyl(x,64.3,6,22,26.99299).fuse(box(x-2,x+2,64.3,70,22,26.99299))
    C=C.fuse(pad)
C=C.cut(box(0,21.5,0,81,0,60)).cut(box(76.5,99,0,81,0,60))
for x in (23.5,74.5):
    C=C.cut(cyl(x,64.3,3))
    pts=[V(x+3.175426*__import__('math').cos(i*3.14159265/3),64.3+3.175426*__import__('math').sin(i*3.14159265/3),22) for i in range(7)]
    C=C.cut(Part.Face(Part.makePolygon(pts)).extrude(V(0,0,2)))
C=C.removeSplitter()
opts={'current':P,'A':A,'B':B,'C':C}
boards={}
for n in ('TA6586','DRV8874'):
    sh=Part.read(R+'PCB/.work/cadplan/%s.step'%n)
    m=sh.copy(); m.rotate(V(0,0,0),V(0,0,1),180); m.translate(V(195.11,-61.973,22.993+2.0)); boards[n]=Part.makeCompound([x for x in m.Solids if x.BoundBox.YMax>50])
    print(n,'solids near port',len(boards[n].Solids),'board rear Y %.2f'%m.BoundBox.YMax,flush=True)
keep={'sw_body':box(10.7,23.7,51,57.7,26.6,32.3),'sw_knob':box(14.7,20.7,57.7,61.7,27.9,30.9),
      'xt30_plug':box(14,23,45.5,50.5,26.6,48.6)}
keep.update(boards)
tyre=[S[i] for i in (3,9)]; servo=[x for x in S if x.BoundBox.ZMax>40 and x.BoundBox.XLength>40]
print('servo',[(x.BoundBox.XMin,x.BoundBox.XMax,x.BoundBox.YMin) for x in servo])
for n,o in opts.items():
    bb=o.BoundBox
    print(n,'solids',len(o.Solids),'valid',o.isValid(),'vol %.1f'%o.Volume,'bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f'%(bb.XMin,bb.XMax,bb.YMin,bb.YMax,bb.ZMin,bb.ZMax))
    for k,v in keep.items():
        print('   %s gap %.2f common %.2f'%(k,o.distToShape(v)[0],o.common(v).Volume if o.distToShape(v)[0]<1e-6 else 0))
    print('   tyre gap %.2f'%min(o.distToShape(t)[0] for t in tyre))
    for i in (128,131): print('   connector',i,'common %.2f'%o.common(S[i]).Volume)
    for sv in servo: print('   M3 head vs servo mount at C ears', [round(cyl(x,64.3,5.5,27.99,31).common(sv).Volume,1) for x in (23.5,74.5)] if n=='C' else '-')
    if n!='current': o.exportStep(OUT+'port_%s.step'%n)
def tris(o):
    v,f=o.tessellate(0.15); return [[[v[i].x,v[i].y,v[i].z] for i in t] for t in f]
d={n:tris(o) for n,o in opts.items()}
bd=boards['TA6586']; d['board']=tris(max(bd.Solids,key=lambda x:x.BoundBox.XLength*x.BoundBox.YLength))
d['keep']={k:[keep[k].BoundBox.XMin,keep[k].BoundBox.XMax,keep[k].BoundBox.YMin,keep[k].BoundBox.YMax] for k in ('sw_body','sw_knob','xt30_plug')}
json.dump(d,open(OUT+'tris.json','w'))
