from ota_ac import *
import json
res={'ota':{},'gmid':{},'dvbe':{}}
for T in (27,-40,-100,-150,-189):
    try:
        d,s=run(deck_ac('tt',T,1.2),None,'cr'); res['ota'][T]=metrics(d,s)
    except Exception as e: res['ota'][T]='ERR '+str(e)[-120:]
    # gm/Id peak, nmos L=1 W=10u
    dk=f""".lib {P}/models/cornerMOSlv.lib mos_tt
.temp {T}
Vd d 0 0.3
Vg g 0 0.4
XM1 d g 0 0 sg13_lv_nmos w=10u l=1u ng=4
.control
dc Vg 0.05 0.9 0.005
wrdata {{out}} i(Vd)
.endc
.end"""
    try:
        d,s=run(dk,None,'cg'); vg=d[:,0]; i=np.abs(d[:,1]); gm=np.gradient(i,vg); g=gm/i
        k=np.argmax(g[5:])+5; res['gmid'][T]=dict(max=float(g[k]),vgs=float(vg[k]),n_eff=float(1/(g[k]*8.617333e-5*(T+273.15))))
    except Exception as e: res['gmid'][T]='ERR'
    dk=f""".lib {P}/models/cornerHBT.lib hbt_typ
.temp {T}
I1 0 c1 10u
I2 0 c2 10u
XQ1 c1 c1 0 0 npn13G2 Nx=1
XQ2 c2 c2 0 0 npn13G2 Nx=8
.control
op
let dv = v(c1)-v(c2)
echo DV $&dv
echo VBE $&v(c1)
.endc
.end"""
    try:
        f='/tmp/c.cir'; open(f,'w').write(dk)
        env=dict(os.environ,SPICE_LIB_DIR='/home/claude/ngs/inst/share/ngspice')
        s=subprocess.run([NG,'-b',f],capture_output=True,text=True,cwd='/home/claude/tt26/cmos5l/sim27',env=env).stdout
        dv=float(re.search(r'DV\s+([-\d.eE+]+)',s).group(1)); vbe=float(re.search(r'VBE\s+([-\d.eE+]+)',s).group(1))
        res['dvbe'][T]=dict(dvbe_mV=dv*1e3,ideal_mV=1e3*8.617333e-5*(T+273.15)*np.log(8),vbe=vbe)
    except Exception as e: res['dvbe'][T]='ERR'
    print(T,res['ota'][T],res['gmid'][T],res['dvbe'][T])
json.dump(res,open('cryo_extrap.json','w'),indent=1)
