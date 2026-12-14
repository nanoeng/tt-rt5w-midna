from ngs import *
import json,itertools
M=json.load(open('/home/claude/tt26/cmos5l/gmid/sizes_misc.json')); PT=json.load(open('ptat_trip_mos.json')); PM=json.load(open('ptat_mos.json'))
ci,ln,lp,t,pr=[M[k] for k in ('cmp_in','cmp_latch_n','cmp_latch_p','cmp_tail','cmp_pre')]
tgn,tgp,ivn,ivp=M['tg_n'],M['tg_p'],M['inv_n'],M['inv_p']
n=lambda nm,d,g,s,w,l: f'X{nm} {d} {g} {s} 0 sg13_lv_nmos w={w}u l={l}u ng=1'
p=lambda nm,d,g,s,w,l: f'X{nm} {d} {g} {s} vdd sg13_lv_pmos w={w}u l={l}u ng=1'
def tg(nm,a,b,gn,gp): return [n(nm+'n',a,gn,b,tgn['W'],.13),p(nm+'p',a,gp,b,tgp['W'],.13)]
def deck(T,chop,vdd=1.2,corner='tt',hbt='typ',tclk=100e-9,ncyc=12):
    c=[n('M1','p1','ci1','tl',ci['W'],ci['L']),n('M2','p2','ci2','tl',ci['W'],ci['L']),n('Mt','tl','clk2','0',t['W'],.13),n('M3','on2','op2','p1',ln['W'],.13),n('M4','op2','on2','p2',ln['W'],.13),
       p('M5','on2','op2','vdd',lp['W'],.13),p('M6','op2','on2','vdd',lp['W'],.13),p('M7','on2','clk2','vdd',pr['W'],.13),p('M8','op2','clk2','vdd',pr['W'],.13)]
    c+=tg('T1','c1','ci1','chopb','chop')+tg('T2','tn','ci2','chopb','chop')+tg('T3','c1','ci2','chop','chopb')+tg('T4','tn','ci1','chop','chopb')
    c+=[n('Ivn','chopb','chop','0',ivn['W'],.13),p('Ivp','chopb','chop','vdd',ivp['W'],.13)]
    return f""".lib {P}/models/cornerMOSlv.lib mos_{corner}
.lib {P}/models/cornerRES.lib res_{hbt}
.temp {T}
.options gmin=1e-13 reltol=2e-3 itl4=100
Vdd vdd 0 {vdd}
Vclk clk2 0 pulse(0 {vdd} 0 0.1n 0.1n {tclk/2} {tclk})
Vch chop 0 {vdd*chop}
XR1 vdd c1 0 rhigh w=0.5u l={PM['rb']}u
XR2 vdd tn 0 rhigh w=0.5u l={PM['rb']-PT['rtn_l']:.2f}u
XRn tn c2 0 rhigh w=0.5u l={PT['rtn_l']}u
XS1 c1 c1 0 0 sg13_lv_nmos w={PM['W1']}u l={PM['L']}u ng=2
XS2 c2 c2 0 0 sg13_lv_nmos w={PM['W1']*PM['K']}u l={PM['L']}u ng=16
Cl1 on2 0 2f
Cl2 op2 0 2f
{chr(10).join(c)}
.control
set ngbehavior=hsa
tran 0.2n {ncyc*tclk} 0 0.5n
wrdata {{out}} v(op2) v(on2)
.endc
.end"""
def decide(d,tclk=100e-9,ncyc=12):
    t=d[:,0]; ts=(np.arange(2,ncyc)+0.45)*tclk
    return float(np.mean(np.interp(ts,t,d[:,1])-np.interp(ts,d[:,2],d[:,3])>0))
if __name__=='__main__':
    res={}
    for T in (-189,-180,-171,-160,-150,-100,27,125):
        r=[]
        for ch in (0,1):
            d,so=run(deck(T,ch),None,'ptc'); r.append(decide(d))
        res[T]=r; print(T,'chop0 high-frac %.2f chop1 %.2f'%tuple(r))
    json.dump(res,open('ptc_results_mos.json','w'))
