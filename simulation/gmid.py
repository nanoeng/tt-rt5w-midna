from ngs import *
import json
res={}
for typ,sub,sgn in (('n','sg13_lv_nmos',1),('p','sg13_lv_pmos',-1)):
  for L in (0.5,1.0,2.0):
    # ngspice: sweep |Vgs| with Vds=0.9 (n) ; for p use source at 1.8
    if typ=='n': dev=f'XM1 d g 0 0 {sub} w=10u l={L}u ng=4'; vd='Vd d 0 0.3'; vg='Vg g 0 0.4'
    else: dev=f'XM1 d g s s {sub} w=10u l={L}u ng=4'; vd='Vd d 0 0.9\nVs s 0 1.2'; vg='Vg g 0 0.9'
    deck=f""".lib {P}/models/cornerMOSlv.lib mos_tt
{vd}
{vg}
{dev}
.control
dc Vg {0.05 if typ=='n' else 0.25} {0.9 if typ=='n' else 1.15} 0.01
wrdata {{out}} i(Vd)
.endc
.end"""
    d,_=run(deck,None,'gmid')
    vgs=d[:,0] if typ=='n' else 1.2-d[:,0]; i=np.abs(d[:,1]); 
    o=np.argsort(vgs); vgs=vgs[o]; i=i[o]
    gm=np.gradient(i,vgs)
    res[f'{typ}_L{L}']=dict(vgs=vgs.tolist(),id_per_w=(i/10).tolist(),gmid=(gm/i).tolist())
    k=np.argmin(abs(gm/i-20)); print(typ,L,'gm/Id=20 @Vgs=%.3f Id/W=%.3e A/um'%(vgs[k],i[k]/10),' max gm/Id=%.1f'%(gm/i).max())
json.dump(res,open('gmid_tt27.json','w'))
