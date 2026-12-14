from cmp_sa import *
import time,json
out={'corners':{}}
t0=time.time()
for c,T,v in itertools.product(['tt','ss','ff','sf','fs'],[-40,27,125],[1.08,1.2,1.32]):
    d,_=run(deck(c,T,v),None,'cmp'); o=offset(d)
    if o is None:   # transient stopped early (non-convergence): retry with Gear integration, keep the flag
        d,_=run(deck(c,T,v).replace('.options itl4=100','.options method=gear itl4=300'),None,'cmp'); o=offset(d); out.setdefault('retried_gear',[]).append(f'{c}_{T}_{v}')
    out['corners'][f'{c}_{T}_{v}']=o
print('corner time',time.time()-t0)
vals=[x*1e3 for x in out['corners'].values() if x is not None]; print('nominal-device offset over PVT (mV): min %.3f max %.3f; failed %d'%(min(vals),max(vals),len(out['corners'])-len(vals)))
import sys
if len(sys.argv)<2: json.dump(out,open('cmp_corners.json','w')); sys.exit()
mc=[]
for seed in range(1,101):
    d,_=run(deck('tt',27,1.2,mm=1,seed=seed),None,'cmp'); o=offset(d)
    if o is not None: mc.append(o*1e3)
m=np.array(mc); print('MC n',len(m),'mean %.2f mV sigma %.2f mV'%(m.mean(),m.std(ddof=1)))
out['mc_mV']=mc; json.dump(out,open('cmp_results.json','w'))
