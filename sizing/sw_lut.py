from ngs import *
import json
out={}
for typ in 'np':
  for L in (0.13,0.25,0.5):
    sub='sg13_lv_nmos' if typ=='n' else 'sg13_lv_pmos'
    if typ=='n': dev=f'XM1 d g 0 0 {sub} w=10u l={L}u ng=4'; src=f'Vd d 0 0.05\nVg g 0 1.8'
    else: dev=f'XM1 d g s s {sub} w=10u l={L}u ng=4'; src=f'Vs s 0 1.8\nVd d 0 1.75\nVg g 0 0'
    deck=f".lib {P}/models/cornerMOSlv.lib mos_tt\n.temp 27\n{src}\n{dev}\n.control\nset ngbehavior=hsa\nop\nlet g = abs(i(Vd))/0.05\nwrdata {{out}} g\n.endc\n.end"
    d,_=run(deck,None,'sw'); out[f'{typ}_L{L}']=float(np.atleast_1d(d.ravel())[-1])/10  # S per um at |VGS|=1.8,|VDS|=50mV
json.dump(out,open('sw_lut_c5l.json','w'));print(out)
