# Top and rear views of the options from tris.json (made by charger_port_options.py).
# Run charger_port_options.py first (tris.json is not kept).
import json, os, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle
H=os.path.dirname(os.path.abspath(__file__)); d=json.load(open(H+'/tris.json'))
titles={'current':'Current (overlaps board)','A':'A: trim arm tips at Y 59.4','B':'B: rear block only (recommended)','C':'C: short arms, new ears Y 64.3'}
fig,ax=plt.subplots(4,2,figsize=(14,18),gridspec_kw={'width_ratios':[1.4,1]})
for row,(k,t) in enumerate(titles.items()):
    a,r=ax[row]
    a.add_collection(PolyCollection([[(p[0],p[1]) for p in tr] for tr in d['board']],facecolors='#3a7d44',edgecolors='none',alpha=.45))
    a.add_collection(PolyCollection([[(p[0],p[1]) for p in tr] for tr in d[k]],facecolors='#e07b39',edgecolors='#e07b39',linewidths=.2))
    for n,(x0,x1,y0,y1) in d['keep'].items():
        a.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,ec='red')); a.text(x0,(y0+y1)/2,n,fontsize=7)
    a.axhline(58.38,color='green',lw=.6,ls='--'); a.text(79,57,'board edge Y 58.4',fontsize=8)
    a.set_xlim(0,98); a.set_ylim(40,92); a.set_aspect('equal'); a.set_title(t+' - top (rear is up)')
    r.add_collection(PolyCollection([[(p[0],p[2]) for p in tr] for tr in d[k]],facecolors='#e07b39',edgecolors='#e07b39',linewidths=.2))
    r.set_xlim(15,83); r.set_ylim(14,30); r.set_aspect('equal'); r.set_title('rear view (X, Z): XT30 right, JST-XH middle')
plt.tight_layout(); plt.savefig(H+'/../../../../reports/2026-12-22-charger-port-options.png',dpi=90)
