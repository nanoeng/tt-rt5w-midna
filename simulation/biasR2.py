from ota27 import *
import json,math,subprocess,os
deck=f""".lib {P}/models/cornerMOSlv.lib mos_tt
.temp 27
Vdd vdd 0 1.2
{bias(0,ideal=True)}
.control
set ngbehavior=hsa
op
echo VB $&v(vbn) $&v(vbp) $&v(vcn) $&v(vcp)
.endc
.end"""
open('/tmp/br.cir','w').write(deck)
env=dict(os.environ,SPICE_LIB_DIR='/home/claude/ngs/inst/share/ngspice')
s=subprocess.run([NG,'-b','/tmp/br.cir'],capture_output=True,text=True,env=env,cwd='.')
l=[x for x in s.stdout.splitlines() if x.startswith('VB')]
if not l: print(s.stdout[-800:],s.stderr[-400:]); raise SystemExit
vbn,vbp,vcn,vcp=map(float,l[0].split()[1:]); print(vbn,vbp,vcn,vcp)
Rs=dict(Rbn=(1.2-vbn)/IT,Rbp=vbp/IT,Rcn=(1.2-vcn)/IB,Rcp=vcp/IB)
out={}
for k,R in Rs.items():
    lt=(R-300)/2956.0; n=2*math.ceil(lt/32); out[k]=dict(l_total=round(lt,2),n=n,l_seg=round(lt/n,3),R=R)
print(out); json.dump(out,open('bias_res.json','w'))
