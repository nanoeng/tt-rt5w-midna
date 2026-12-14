from ota27 import *
def deck_ac(corner='tt',T=27,vdd=1.2,vcm=0.6,mm=0,CL=1e-12,extra=''):
    return f""".lib {P}/models/cornerMOSlv.lib mos_{corner}{'_mismatch' if mm else ''}
.lib {P}/models/cornerRES.lib res_{ {'tt':'typ','ss':'wcs','ff':'bcs','sf':'typ','fs':'typ'}[corner] }
.temp {T}
Vdd vdd 0 {vdd}
{bias(mm)}
{ota_core(mm)}
Vp inp 0 dc {vcm} ac 1
Lfb out inn 1G
Cfb inn 0 1G
CL out 0 {CL}
{extra}
.control
op
let pw = -i(Vdd)*{vdd}
echo PWR $&pw
ac dec 40 1 1G
let g = db(v(out))
let ph = 180/pi*cph(v(out))
wrdata {{out}} g ph
.endc
.end"""
def metrics(d,stdout):
    f=d[:,0]; g=d[:,1]; ph=d[:,3]
    pw=float(re.search(r'PWR\s+([-\d.eE+]+)',stdout).group(1))
    a0=g[0]; k=np.where(g<0)[0]; 
    if len(k)==0: return dict(A0=a0,ft=None,PM=None,P_uW=pw*1e6)
    k=k[0]; fu=np.interp(0,[g[k],g[k-1]],[f[k],f[k-1]]); phu=np.interp(fu,f,ph)
    return dict(A0=a0,ft=fu,PM=180+phu if phu<0 else phu-180+180,P_uW=pw*1e6)
if __name__=='__main__':
    d,s=run(deck_ac(),None,'acT')
    print(metrics(d,s)); print(s[-600:] if 'Error' in s else '')
