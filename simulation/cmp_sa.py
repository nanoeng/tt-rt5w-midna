from ngs import *
import json,itertools
import json as _J; _M=_J.load(open('/home/claude/tt26/cmos5l/gmid/sizes_misc.json'))
SZ=dict(M1=(_M['cmp_in']['W'],_M['cmp_in']['L']),M2=(_M['cmp_in']['W'],_M['cmp_in']['L']),M3=(_M['cmp_latch_n']['W'],0.13),M4=(_M['cmp_latch_n']['W'],0.13),M5=(_M['cmp_latch_p']['W'],0.13),M6=(_M['cmp_latch_p']['W'],0.13),M7=(_M['cmp_pre']['W'],0.13),M8=(_M['cmp_pre']['W'],0.13),Mt=(_M['cmp_tail']['W'],0.13))
def deck(corner,T,vdd,mm=0,seed=1,vmax=30e-3,ncyc=240,tclk=100e-9):
    n=lambda nm,d,g,s,k: f'X{nm} {d} {g} {s} 0 sg13_lv_nmos w={SZ[k][0]}u l={SZ[k][1]}u ng=1 mm_ok={mm}'
    p=lambda nm,d,g,s,k: f'X{nm} {d} {g} {s} vdd sg13_lv_pmos w={SZ[k][0]}u l={SZ[k][1]}u ng=1 mm_ok={mm}'
    cells='\n'.join([n('M1','p1','inp','tl','M1'),n('M2','p2','inn','tl','M2'),n('M3','on','op','p1','M3'),n('M4','op','on','p2','M4'),
      p('M5','on','op','vdd','M5'),p('M6','op','on','vdd','M6'),p('M7','on','clk','vdd','M7'),p('M8','op','clk','vdd','M8'),n('Mt','tl','clk','0','Mt')])
    tend=ncyc*tclk
    return f""".lib {P}/models/cornerMOSlv.lib mos_{corner}{'_mismatch' if mm else ''}
.temp {T}
.options itl4=100 gmin=1e-10 reltol=2e-3
Vdd vdd 0 {vdd}
Vclk clk 0 pulse(0 {vdd} 0 0.1n 0.1n {tclk/2} {tclk})
Vn inn 0 0.6
Vp inp 0 pwl(0 {0.6-vmax} {tend} {0.6+vmax})
Cl1 on 0 2f
Cl2 op 0 2f
{cells}
.control
set rndseed={seed}
tran 0.2n {tend} 0 0.5n
wrdata {{out}} v(op) v(on)
.endc
.end"""
def offset(d,vmax=30e-3,ncyc=240,tclk=100e-9):
    if d[-1,0] < 0.99*ncyc*tclk: return None
    t=d[:,0]; ts=(np.arange(ncyc)+0.45)*tclk
    dec=np.interp(ts,t,d[:,1])-np.interp(ts,d[:,2],d[:,3]); x=-vmax+2*vmax*ts/(ncyc*tclk)
    # first crossing from negative to positive decision
    neg=np.where(dec<0)[0]
    if len(neg)==0 or neg[-1]==len(dec)-1: return None
    return float(x[neg[-1]+1])
if __name__=='__main__':
    d,so=run(deck('tt',27,1.2),None,'cmp'); print(offset(d), 'rows',d.shape); print(so[-300:] if offset(d)[0] is None else '')
