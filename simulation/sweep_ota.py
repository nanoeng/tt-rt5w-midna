from ota_ac import *
import itertools, json, time, sys
out={}; t0=time.time()
for c,T,v in itertools.product(['tt','ss','ff','sf','fs'],[-40,27,125],[1.08,1.2,1.32]):
    try:
        d,s=run(deck_ac(c,T,v),None,'sw'); m=metrics(d,s)
    except Exception as e: m={'err':str(e)[:200]}
    out[f'{c}_{T}_{v}']=m
print(time.time()-t0)
json.dump(out,open('ota_corners.json','w'),indent=1)
ok=[m for m in out.values() if 'A0' in m]
for k in ('A0','PM','P_uW'): 
    vals=[m[k] for m in ok if m.get(k) is not None]; print(k,min(vals),max(vals))
print('GBW MHz',min(m['ft'] for m in ok if m['ft'])/1e6,max(m['ft'] for m in ok if m['ft'])/1e6, 'n ok',len(ok),'of',len(out))
