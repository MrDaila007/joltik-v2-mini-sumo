# ngspice check of Q2 load switch. Level-1 PMOS fitted to AO4447A (gm 65 S at 18.5 A); estimate model, not vendor.
import subprocess,itertools,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../.."));os.makedirs(".work",exist_ok=True)
# run: source PCB/scripts/pcb-env.sh; python3 PCB/docs/calculations/rev22_power_switch_sim.py
def run(vbat,vth,mode,iload=0.05,cbulk=1500e-6,cgs=4.7e-6,cgd=100e-9):
    if mode=="hot":   # switch already ON, battery plugged in (20 us edge)
        src="Vb bat 0 PWL(0 0 1m 0 1.02m %g)"%vbat; on="Von on 0 1"; off="Voff off 0 0"; tstop=.12
    elif mode=="on":  # battery present, switch ON at 10 ms
        src="Vb bat 0 %g"%vbat; on="Von on 0 PWL(0 0 10m 0 10.01m 1)"; off="Voff off 0 PWL(0 1 10m 1 10.01m 0)"; tstop=.12
    else:             # switch OFF at 500 ms under load
        src="Vb bat 0 %g"%vbat; on="Von on 0 PWL(0 1 500m 1 500.01m 0)"; off="Voff off 0 PWL(0 0 500m 0 500.01m 1)"; tstop=.53
    ic = "" 
    net=f"""t
{src}
Rh bat b1 30m
Lh b1 s 0.5u
M1 d g s s P W=1 L=1
.model P PMOS(level=1 vto=-{vth} kp=114)
Dbody d s DB
.model DB D(is=1n rs=10m)
Cgsi g s 4.4n
Cgdi g d 0.6n
Cgs g s {cgs}
Cgd g d {cgd}
Rpu s g 470k
Son g n1 on 0 SW
Rg n1 0 47k
Soff g n2 off 0 SW
Roff n2 s 1k
.model SW SW(vt=0.5 ron=1 roff=1g)
{on}
{off}
Rc d c 10m
C1 c 0 {cbulk}
Bload d 0 i = {iload}*u(v(d)-1) * min(1,max(0,v(d)-1))
Rbleed d 0 10k
.control
set wr_singlescale
tran 5u {tstop} 0 20u
wrdata /tmp_unused v(d) v(s) v(g) i(Vb)
quit 0
.endc
.end
"""
    out=".work/o.txt"
    open(".work/sw.cir","w").write(net.replace("/tmp_unused",out))
    subprocess.run(["ngspice","-b",".work/sw.cir"],capture_output=True,check=True)
    r=[list(map(float,l.split())) for l in open(out)]
    ipk=max(-x[4] for x in r)
    p=[(x[0],(x[2]-x[1])*-x[4]) for x in r]
    E=sum(p[i][1]*(p[i][0]-p[i-1][0]) for i in range(1,len(p)) if (mode!="off" or p[i][0]>=.5))
    t90=next((x[0] for x in r if x[1]>0.9*vbat),None)
    return ipk,max(v for t,v in p if mode!="off" or t>=.5),E,t90,r[-1][1]
for vbat,vth,mode in itertools.product([8.4,12.6],[1.2,1.7,2.2],["hot","on","off"]):
    il={8.4:6.3,12.6:3.3}[vbat] if mode=="off" else 0.05
    ipk,pp,E,t90,vend=run(vbat,vth,mode,il)
    print(f"{vbat:5} Vth{vth} {mode:3} Ipk={ipk:5.2f}A Ppk={pp:5.1f}W E={E*1000:6.1f}mJ t90={t90} Vd_end={vend:.2f}")
    if mode!="off": assert ipk<5 and vend>0.95*vbat,"inrush"
    else: assert E<0.1 and vend<1.2,"turn-off"
print("PASS")
