"""Re-tune the PTAT comparator tap resistor for VDD=1.2 V (trip target -171 C at tt/1.2V/typ, as in the 1.8 V design) and tabulate the PVT trip."""
from ptat_mos2 import *
import itertools,json
TARGET=-171.0
RES={'tt':'typ','ss':'wcs','ff':'bcs','sf':'typ','fs':'typ'}
def trip1(rtn,corner='tt',vdd=1.2):
    d,s=run(deck2(rtn,corner=corner,res=RES[corner],vdd=vdd).replace('dc temp -196 125 5','dc temp -196 125 1'),None,'pm3')
    T=d[:,0]; dv=d[:,1]*1e3; i=np.where(np.diff(np.sign(dv))!=0)[0]
    return T,dv,d[:,3]*1e3,[float(np.interp(0,[dv[k+1],dv[k]],[T[k+1],T[k]])) if dv[k+1]<dv[k] else float(np.interp(0,[dv[k],dv[k+1]],[T[k],T[k+1]])) for k in i]
lo,hi=3.0,9.0
for _ in range(14):
    mid=(lo+hi)/2; t=trip1(mid)[3]
    if not t: lo=mid; continue            # no crossing: tap too small
    if t[0]>TARGET: hi=mid
    else: lo=mid
rtn=round((lo+hi)/2,2); T,dv,dd,tr=trip1(rtn); print('rtn_l',rtn,'trip tt/1.2',tr)
out={'rtn_l':rtn,'trip':{}}
for c,v in itertools.product(RES,(1.08,1.2,1.32)):
    t=trip1(rtn,c,v)[3]; out['trip'][f'{c}_{v}']=[round(x,1) for x in t]; print(c,v,t)
Ts=list(range(-196,125,5)); out['T']=[float(x) for x in Ts]; out['dvgs_mV']=[float(np.interp(x,T,dd)) for x in Ts]
json.dump(out,open('ptat_trip_mos.json','w'))
