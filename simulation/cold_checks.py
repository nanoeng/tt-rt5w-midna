"""1.2 V-specific checks: (a) DAC compliance when the dual-slope switch drops I*Ron (Ron measured, incl. 84 K, extrapolated model), (b) integrator reset/gain at 84 K, (c) headroom of OTA nodes."""
from dac_sim import *
import json,integ_tran as it
out={}
dsw=json.load(open('dsw_results.json'))
for key,(c,T) in {'tt_27':('tt',27),'ss_125':('ss',125),'ff_-40':('ff',-40),'tt_-189':('tt',-189)}.items():
    ron=0.05/dsw[f'{key}_en1_cm0.6']
    base=np.array([iout(k,corner=c,T=T) for k in (0,1,32,63)])
    lsb=(base[3]-base[0])/63
    # DAC output node = VCM + I*Ron
    res=[]
    for code in (1,32,63):
        i0=base[[0,1,32,63].index(code)]; vo=0.6+i0*ron
        d=deck(code,corner=c,T=T).replace('Vo o 0.6',f'Vo o {vo:.4f}'); open('/tmp/dacc.cir','w').write(d)
        env=dict(os.environ,SPICE_LIB_DIR='/home/claude/ngs/inst/share/ngspice')
        s=subprocess.run([NG,'-b','/tmp/dacc.cir'],capture_output=True,text=True,cwd='.',env=env).stdout
        i1=float(re.search(r'IOUT\s+([-\d.eE+]+)',s).group(1)); res.append(dict(code=code,I0_uA=i0*1e6,Vo=vo,I_loaded_uA=i1*1e6,err_LSB=(i1-i0)/lsb))
    out[key]=dict(Ron=ron,lsb_nA=lsb*1e9,compliance=res); print(key,'Ron %.0f'%ron,[ (r['code'],round(r['Vo'],3),round(r['err_LSB'],3)) for r in res])
# integrator at 84 K (model extrapolated below -40 C)
rc={}
for c,T,v in [('tt',-189,1.2),('ss',-189,1.08),('ff',-189,1.32)]:
    try:
        d,s=run(it.deck(c,T,v),None,'itc'); t=d[:,0]; y=d[:,1]
        dv=np.interp(5.9e-6,t,y)-np.interp(0.9e-6,t,y); ideal=-10e-9*1e-6/it.CF
        rc[f'{c}_{T}_{v}']=dict(dV=dv,err_pct=100*(dv-ideal)/ideal,out_rest=float(np.interp(0.15e-6,t,y))); print(c,T,v,rc[f'{c}_{T}_{v}'])
    except Exception as e: rc[f'{c}_{T}_{v}']='ERR '+str(e)[-200:]; print(c,T,v,'ERR',rc[f'{c}_{T}_{v}'])
out['integrator_84K']=rc
json.dump(out,open('cold_checks.json','w'),indent=1)
