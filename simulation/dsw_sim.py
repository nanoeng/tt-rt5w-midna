from ngs import *
import json
M=json.load(open('/home/claude/tt26/cmos5l/gmid/sizes_misc.json')); tgn,tgp=M['tg_n'],M['tg_p']
out={}
for corner,T in (('tt',27),('ss',125),('ff',-40),('tt',-189)):
  for en in (0,1):
    for cm in (0.3,0.6,0.9):
        deck=f""".lib {P}/models/cornerMOSlv.lib mos_{corner}
.temp {T}
Vdd vdd 0 1.2
Ven en 0 {1.2*en}
Venb enb 0 {1.2*(1-en)}
Va a 0 {cm+0.025}
Vb b 0 {cm-0.025}
Xn a en b 0 sg13_lv_nmos w={tgn['W']}u l=0.13u ng=1
Xp a enb b vdd sg13_lv_pmos w={tgp['W']}u l=0.13u ng=1
.control
set ngbehavior=hsa
op
wrdata {{out}} i(Va)
.endc
.end"""
        d,s=run(deck,None,'dsw'); i=abs(float(np.ravel(d)[-1])); out[f'{corner}_{T}_en{en}_cm{cm}']=i
        if en: print(corner,T,'cm',cm,'Ron = %.0f ohm'%(0.05/i))
        elif cm==0.6: print(corner,T,'off leakage %.3g A'%i)
json.dump(out,open('dsw_results.json','w'))
