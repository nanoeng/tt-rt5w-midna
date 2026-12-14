from ota_ac import *
import json
out={}
for T in (-40,27,125):
    deck=f""".lib {P}/models/cornerMOSlv.lib mos_tt
.lib {P}/models/cornerRES.lib res_typ
.temp {T}
Vdd vdd 0 1.2
{bias(0)}
{ota_core(0)}
Vp inp 0 dc 0.6 ac 1
Lfb out inn 1G
Cfb inn 0 1G
CL out 0 1p
.control
set ngbehavior=hsa
noise v(out) Vp dec 20 10 10meg
setplot noise1
let vi = sqrt(inoise_spectrum^2)
wrdata {{out}} vi
let tot = inoise_total
echo TOT $&tot
setplot noise2
echo TOT2 $&inoise_total
.endc
.end"""
    d,s=run(deck,None,'nz')
    f=d[:,0]; vi=d[:,1]
    import numpy as np
    k=lambda fq: float(np.interp(fq,f,vi))*1e9
    tot=re.search(r'TOT2\s+([-\d.eE+]+)',s); 
    out[T]=dict(n1k=k(1e3),n100k=k(1e5),n10=k(10),tot_uV=float(tot.group(1))*1e6 if tot else None)
    print(T,out[T])
json.dump(out,open('ota_noise.json','w'))
