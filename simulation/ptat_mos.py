"""Weak-inversion MOS PTAT (delta-VGS, 8:1 W ratio, same L, same bias current) + threshold network for the chopped comparator. PDK PSP103 models only."""
from ngs import *
import json,itertools,math
import json as J
G=J.load(open('/home/claude/tt26/cmos5l/gmid/lut_c5l_12V.json'))
def idw_wi(L,gm_id=24):
    t=G[f'n_L{L}_V0.3']; g=np.array(t['gm_id']); k=np.argmax(g); return float(np.interp(gm_id,g[k:][::-1],np.array(t['id_w'])[k:][::-1]))
L=1.0; I=2e-6; W1=round(I/idw_wi(L),2); K=8
def deck(T,rb,rtp=None,rtn=None,corner='tt',res='typ',vdd=1.2,w1=None):
    w1=w1 or W1
    tp=''
    if rtp: tp=f"XRa vdd c1 0 rhigh w=0.5u l={rtp}u\nXRb vdd tn 0 rhigh w=0.5u l={rtp}u\nXRn tn c2 0 rhigh w=0.5u l={rtn}u\n"
    return f""".lib {P}/models/cornerMOSlv.lib mos_{corner}
.lib {P}/models/cornerRES.lib res_{res}
.temp {T}
Vdd vdd 0 {vdd}
XR1 vdd c1 0 rhigh w=0.5u l={rb}u
XR2 vdd c2 0 rhigh w=0.5u l={rb}u
{tp}XM1 c1 c1 0 0 sg13_lv_nmos w={w1}u l={L}u ng=1
XM2 c2 c2 0 0 sg13_lv_nmos w={w1*K}u l={L}u ng={K}
.options gmin=1e-14
.control
set ngbehavior=hsa
op
wrdata {{out}} v(c1) v(c2)
.endc
.end"""
def op(T,rb,**kw):
    d,s=run(deck(T,rb,**kw),None,'pm'); r=np.ravel(d); return r[1],r[3],None
if __name__=='__main__':
    rb=250.0
    for it in range(4):
        v1,v2,_=op(27,rb); i1=(1.2-v1)/(2956*rb+300); R=(1.2-v1)/I; rb=(R-300)/2956; print('iter',it,'VGS1 %.3f'%v1,'I1 %.2f uA'%(i1*1e6),'rb',round(rb,1))
    print('W1',W1,'W2',W1*K,'rb',rb)
    json.dump(dict(W1=W1,K=K,L=L,rb=round(rb,1),I=I),open('ptat_mos.json','w'))
