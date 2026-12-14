"""RTAMT + Psy-TaLiRo (staliro) with ngspice+PDK (PSP103 via OSDI) in the loop. Requirement thresholds are verification targets chosen by me."""
import sys,json,time; sys.path[:0]=['/home/claude/tt26/cmos5l/sim27']
import numpy as np
from ota_ac import *
import integ_tran as it
from staliro import staliro, TestOptions, models, Sample
from staliro.specifications import rtamt as srt
from staliro.optimizers import DualAnnealing
CORN=['tt','ss','ff','sf','fs']
REQ={'R1_A0_ge_40dB':'always(a0 >= 40.0)','R2_PM_ge_60deg':'always(pm >= 60.0)','R3_GBW_ge_5MHz':'always(gbw >= 5.0)',
     'R4_power_le_100uW':'always(p <= 100.0)','R5_integ_gainerr_le_2pct':'always(ge <= 2.0)'}
COLS={'a0':0,'pm':1,'gbw':2,'p':3,'ge':4}
SPECS={k:srt.parse_dense(v,COLS) for k,v in REQ.items()}
BOUNDS=dict(T=(-40.,125.),VDD=(1.08,1.32),corner=(0.,4.99))
NAMES=list(BOUNDS); CACHE={}
def sim(th):
    key=tuple(round(v,2) for v in th)
    if key in CACHE: return CACHE[key]
    T,V,ci=th; c=CORN[int(ci)]
    d,s=run(deck_ac(c,T,V),None,'v27'); m=metrics(d,s)
    dd,_=run(it.deck(c,T,V),None,'v27t'); t=dd[:,0]; y=dd[:,1]
    dv=np.interp(5.9e-6,t,y)-np.interp(0.9e-6,t,y); ideal=-10e-9*1e-6/it.CF
    r=[m['A0'],m['PM'],m['ft']/1e6,m['P_uW'],100*abs(dv-ideal)/abs(ideal)]
    CACHE[key]=r; return r
def trace(th):
    r=sim(th); return [0.0,1.0],[r,r]
def make_model():
    @models.model()
    def model(sample: Sample):
        t,st=trace([float(sample.static[n]) for n in NAMES]); return models.Result(times=t,states=st,extra=None)
    return model
def rob_all(th):
    t,st=trace(th); tr=models.Trace(times=t,states=st); return {k:float(s.evaluate(tr).value) for k,s in SPECS.items()}
if __name__=='__main__':
    out={'nominal':rob_all([27.,1.2,0.0])}; print(out['nominal'],flush=True)
    opts=lambda n:TestOptions(runs=1,iterations=n,static_inputs={k:BOUNDS[k] for k in NAMES},seed=1)
    fal={}
    for k,spec in SPECS.items():
        t0=time.time(); runs=staliro(make_model(),spec,DualAnnealing(),opts(30))
        ev=runs[0].evaluations; b=min(ev,key=lambda e:e.cost)
        fal[k]=dict(rho_min=float(b.cost),theta={n:float(b.sample.static[n]) for n in NAMES},evals=len(ev),secs=round(time.time()-t0,1),falsified=bool(b.cost<0))
        print(k,fal[k],flush=True)
    out['falsification']=fal; out['n_unique_sims']=len(CACHE)
    json.dump(out,open('/home/claude/tt26/cmos5l/stl/out27/stl_results.json','w'),indent=1)
