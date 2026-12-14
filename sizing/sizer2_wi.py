import json,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from sizer import idw
SW=json.load(open('/home/claude/tt26/cmos5l/gmid/sw_lut_c5l.json'))
R={}
# weak inversion (gm/ID>=20) everywhere a gm/ID is defined
wu=0.5e-6/idw('n',1.0,0.5,20); R['dac_unit']=dict(W=round(wu,3),L=1.0,gm_id=20,ID_uA=0.5,note='binary-weighted by unit multiples')
R['dac_sw_msb']=dict(W=round(max(1/(160*SW['n_L0.13']),0.30),3),L=0.13,Ron_target=160)
R['reset_sw']=dict(W=0.3,L=0.13,Ron_target=1500)
Ib=10e-6
R['cmp_in']=dict(type='n',L=0.25,gm_id=24,ID_uA=10,W=round(Ib/idw('n',0.25,0.5,24),3))
R['cmp_latch_n']=dict(type='n',L=0.13,gm_id=20,ID_uA=10,W=round(Ib/idw('n',0.13,0.5,20),3))
R['cmp_latch_p']=dict(type='p',L=0.13,gm_id=20,ID_uA=10,W=round(Ib/idw('p',0.13,0.5,20),3))
R['cmp_tail']=dict(type='n',L=0.13,gm_id=20,ID_uA=20,W=round(2*Ib/idw('n',0.13,0.2,20),3))
R['cmp_pre']=dict(type='p',L=0.13,Ron_target=3000,W=round(max(1/(3000*SW['p_L0.13']),0.30),3))
# chopper / dual-slope transmission gates (triode switches; Ron<=1k each at 0.9V CM by sw_lut at |VGS|=1.8)
R['tg_n']=dict(W=round(max(1/(1000*SW['n_L0.13']),0.30),3),L=0.13); R['tg_p']=dict(W=round(max(1/(1000*SW['p_L0.13']),0.60),3),L=0.13)
R['inv_n']=dict(W=0.30,L=0.13); R['inv_p']=dict(W=0.60,L=0.13)
R['cmp_tail']['W']=round(R['cmp_tail']['W']/2,3); R['cmp_tail']['note']='clocked (gate at VDD): gm/ID LUT not applicable; halved after transient offset check'
json.dump(R,open('sizes_misc.json','w'),indent=1); print(json.dumps(R))
