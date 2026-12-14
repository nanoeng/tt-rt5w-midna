from ota27 import *
import json,itertools
import json as _J; RSW=_J.load(open("/home/claude/tt26/cmos5l/gmid/sizes_misc.json"))["reset_sw"]["W"]
VCM=0.6; CF=100e-15; CDET=200e-15; CL=0.2e-12
def deck(corner,T,vdd):
    return f""".lib {P}/models/cornerMOSlv.lib mos_{corner}
.lib {P}/models/cornerRES.lib res_typ
.temp {T}
Vdd vdd 0 {vdd}
{bias(0)}
{ota_core(0)}
Vp inp 0 {VCM}
Cf out inn {CF}
Cdet inn 0 {CDET}
CL out 0 {CL}
XSW out rst inn 0 sg13_lv_nmos w={RSW}u l=0.13u ng=1
Vrst rst 0 pulse({vdd} 0 200n 1n 1n 100u 200u)
Iq 0 inn pulse(0 0 0 1n 1n 1u 100u)
.control
set ngbehavior=hsa
tran 2n 6u
wrdata {{out}} v(out) 
.endc
.end""".replace("pulse(0 0 0 1n 1n 1u 100u)","pulse(0 10n 1u 1n 1n 1u 100u)")
def main():
    res={}
    for c,T,v in [('tt',27,1.2),('ss',125,1.08),('ff',-40,1.32),('ss',-40,1.08),('ff',125,1.32),('sf',27,1.2),('fs',27,1.2)]:
        try:
            d,s=run(deck(c,T,v),None,'it'); t=d[:,0]; y=d[:,1]
            y0=np.interp(0.9e-6,t,y); yend=np.interp(5.9e-6,t,y)
            dv=yend-y0; ideal=-10e-9*1e-6/CF
            res[f'{c}_{T}_{v}']=dict(dV=dv,ideal=ideal,err_pct=100*(dv-ideal)/ideal)
            print(c,T,v,'dV=%.4f V ideal %.4f err %.2f %%'%(dv,ideal,100*(dv-ideal)/ideal))
        except Exception as e: print(c,T,v,'ERR',str(e)[-300:])
    json.dump(res,open('integ_tran.json','w'))
if __name__=='__main__': main()
