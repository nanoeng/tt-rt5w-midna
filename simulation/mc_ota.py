from ota_ac import *
import json,sys
N=200; offs=[]; A0=[]
for seed in range(1,N+1):
    dk=f""".lib {P}/models/cornerMOSlv.lib mos_tt_mismatch
.lib {P}/models/cornerRES.lib res_typ
.temp 27
Vdd vdd 0 1.2
{bias(1)}
{ota_core(1)}
Vp inp 0 dc 0.6
Lfb out inn 1G
Cfb inn 0 1G
CL out 0 1p
.control
set rndseed={seed}
op
let vos = v(out)-0.6
echo VOS $&vos
.endc
.end"""
    f='/tmp/mc.cir'; open(f,'w').write(dk)
    env=dict(os.environ,SPICE_LIB_DIR='/home/claude/ngs/inst/share/ngspice')
    r=subprocess.run([NG,'-b',f],capture_output=True,text=True,cwd='/home/claude/tt26/cmos5l/sim27',env=env).stdout
    m=re.search(r'VOS\s+([-\d.eE+]+)',r)
    if m: offs.append(float(m.group(1))*1e3)
o=np.array(offs); print('N',len(o),'mean mV %.3f sigma mV %.3f  min %.2f max %.2f'%(o.mean(),o.std(ddof=1),o.min(),o.max()))
json.dump(dict(vos_mV=o.tolist()),open('ota_mc.json','w'))
