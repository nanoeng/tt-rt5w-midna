from ptat_mos import *
PM=json.load(open('ptat_mos.json'))
def deck2(rtn,corner='tt',res='typ',vdd=1.2,T=27,sweep=True):
    rb=PM['rb']; w1=PM['W1']
    return f""".lib {P}/models/cornerMOSlv.lib mos_{corner}
.lib {P}/models/cornerRES.lib res_{res}
Vdd vdd 0 {vdd}
XR1 vdd c1 0 rhigh w=0.5u l={rb}u
XR2 vdd tn 0 rhigh w=0.5u l={rb-rtn:.2f}u
XRn tn c2 0 rhigh w=0.5u l={rtn}u
XM1 c1 c1 0 0 sg13_lv_nmos w={w1}u l={PM['L']}u ng=2
XM2 c2 c2 0 0 sg13_lv_nmos w={w1*PM['K']}u l={PM['L']}u ng=16
.options gmin=1e-14
.control
set ngbehavior=hsa
dc temp -196 125 5
let dv=v(c1)-v(tn)
wrdata {{out}} dv v(c1)-v(c2) v(c1)
.endc
.end"""
def trip(rtn,**kw):
    d,s=run(deck2(rtn,**kw),None,'pm2'); T=d[:,0]; dv=d[:,1]*1e3
    i=np.where(np.diff(np.sign(dv))!=0)[0]
    return T,dv,[round(float(np.interp(0,[dv[k+1],dv[k]],[T[k+1],T[k]])),1) for k in i],d[:,3]*1e3
if __name__=='__main__':
    for l in (2.0,3.0,4.0,5.0,6.0):
        T,dv,t,dd=trip(l); print('Rtn l',l,'R=%.1fk'%((2956*l+300)/1e3),'trip',t,'dVGS(27)=%.1f dVGS(-189)=%.1f mV'%(np.interp(27,T,dd),np.interp(-189,T,dd)))
