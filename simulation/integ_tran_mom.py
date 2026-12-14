from integ_tran import *
import json
CMOM=100.153e-15   # measured from cap_cmomi 10x10um M1-M4 (cap/cap.py)
def deckm(corner,T,vdd):
    d=deck(corner,T,vdd)
    d=d.replace(f"Cf out inn {CF}","Xcf out inn cap_cmomi w=10u l=10u mmin=1 mmax=4 feed=double")
    return d.replace(".temp",f".include {P}/models/cap_cmomi.lib\n.temp",1)
res={}
for c,T,v in [('tt',27,1.2),('ss',125,1.08),('ff',-40,1.32),('ss',-40,1.08),('ff',125,1.32),('sf',27,1.2),('fs',27,1.2)]:
    d,s=run(deckm(c,T,v),None,'itm'); t=d[:,0]; y=d[:,1]
    y0=np.interp(0.9e-6,t,y); yend=np.interp(5.9e-6,t,y); dv=yend-y0; ideal=-10e-9*1e-6/CMOM
    res[f'{c}_{T}_{v}']=dict(dV=dv,ideal=ideal,err_pct=100*(dv-ideal)/ideal)
    print(c,T,v,'dV=%.4f V ideal(C=100.153f) %.4f err %.2f %%'%(dv,ideal,100*(dv-ideal)/ideal))
json.dump(res,open('integ_tran_mom.json','w'),indent=1)
