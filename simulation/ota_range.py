"""Unity-gain follower DC sweep: usable input/output range of the OTA at VDD=1.2 V (error vs ideal <= 1 %, and <=10 mV absolute)."""
from ota27 import *
import json
RES={'tt':'typ','ss':'wcs','ff':'bcs'}
out={}
for c,T,v in [('tt',27,1.2),('ss',125,1.08),('ff',-40,1.32),('tt',-189,1.2),('ss',-189,1.08),('ff',-189,1.32)]:
    deck=f""".lib {P}/models/cornerMOSlv.lib mos_{c}
.lib {P}/models/cornerRES.lib res_{RES[c]}
.temp {T}
Vdd vdd 0 {v}
{bias(0)}
{ota_core(0)}
Vp inp 0 0.3
Vfb out inn 0
.control
set ngbehavior=hsa
dc Vp 0.05 {v-0.05} 0.01
wrdata {{out}} v(out) v(vbn)
.endc
.end"""
    try:
        d,s=run(deck,None,'orng'); vin=d[:,0]; vo=d[:,1]
        # Vfb is 0 V source: out=inn node merged; |vo-vin|<=10mV region
        ok=np.abs(vo-vin)<=0.010; lo=vin[ok].min() if ok.any() else None; hi=vin[ok].max() if ok.any() else None
        out[f'{c}_{T}_{v}']=dict(lin_lo=float(lo) if lo is not None else None,lin_hi=float(hi) if hi is not None else None,at_0p6_err_mV=float(1e3*(np.interp(0.6,vin,vo)-0.6)))
    except Exception as e: out[f'{c}_{T}_{v}']='ERR '+str(e)[-150:]
    print(c,T,v,out[f'{c}_{T}_{v}'])
json.dump(out,open('ota_range.json','w'),indent=1)
