"""Jespers/Murmann gm/Id design flow on IHP PSP103 look-up tables. Every width is W = ID / (ID/W)(gm/ID, L, VDS) from tables."""
import json, itertools, numpy as np
T=json.load(open('/home/claude/tt26/cmos5l/gmid/lut_c5l_12V.json'))
def q(typ,L,vds,gmid,key):
    t=T[f'{typ}_L{L}_V{vds}']; g=np.array(t['gm_id']); k=np.argsort(g)[::-1]
    # gm/id decreases with vgs: interpolate over monotonic region (descending)
    idx=np.argmax(g); gg=g[idx:]; 
    return float(np.interp(gmid,gg[::-1],np.array(t[key])[idx:][::-1]))
def idw(typ,L,vds,g): return q(typ,L,vds,g,'id_w')
def sg(typ,L,vds,g): return q(typ,L,vds,g,'gm_gds')
def ft(typ,L,vds,g): return q(typ,L,vds,g,'ft_MHz')
# ---------------- specs (design targets; my choices, stated in deck) ----------------
GBW=10e6; CL=1e-12; A0_DB_MIN=56.0; NOISE_FACTOR_MAX=6.0; FT_MULT=3; AREA_IN_MIN=30.0   # um^2
gm1=2*np.pi*GBW*CL
ROLE={'in':('n',0.85),'src':('p',0.15),'cp':('p',0.3),'cn':('n',0.3),'mir':('n',0.15),'tail':('n',0.3)}
best=None; mx=dict(A0=0,nf=9,ft=0,ar=0)
Ls=[0.5,1.0,2.0,4.0]; Lc=[0.25,0.5,1.0]
for g1,L1,g3,L3,g5,L5,g7,L7,g9,L9 in itertools.product((24,26,28),(1.0,2.0,4.0),(20,24),Ls,(20,24),Lc,(20,24),Lc,(20,24),Ls):
    ID1=gm1/g1; ID3=2*ID1; ID5=ID1
    gmv=dict(g1=gm1, g3=g3*ID3, g5=g5*ID5, g7=g7*ID5, g9=g9*ID5)
    ro=lambda role,L,g,Id: sg(role[0],L,role[1],g)/(g*Id)
    r1=ro(ROLE['in'],L1,g1,ID1); r3=ro(ROLE['src'],L3,g3,ID3); r5=ro(ROLE['cp'],L5,g5,ID5); r7=ro(ROLE['cn'],L7,g7,ID5); r9=ro(ROLE['mir'],L9,g9,ID5)
    Rup=gmv['g5']*r5*(1/(1/r3+1/r1)); Rdn=gmv['g7']*r7*r9
    Rout=1/(1/Rup+1/Rdn); A0=20*np.log10(gm1*Rout)
    nf=1+gmv['g3']/gm1+gmv['g9']/gm1
    fts=[ft('n',L1,0.85,g1),ft('p',L5,0.3,g5),ft('n',L7,0.3,g7),ft('n',L9,0.15,g9),ft('p',L3,0.15,g3)]
    W1=ID1/idw('n',L1,0.85,g1)
    mx['A0']=max(mx['A0'],A0); mx['nf']=min(mx['nf'],nf); mx['ft']=max(mx['ft'],min(fts)); mx['ar']=max(mx['ar'],W1*L1)
    cnt=globals().setdefault('cnt',[0,0,0,0]); cnt[0]+=A0>=A0_DB_MIN; cnt[1]+=nf<=NOISE_FACTOR_MAX; cnt[2]+=min(fts)>=FT_MULT*GBW/1e6; cnt[3]+=W1*L1>=AREA_IN_MIN
    if A0<A0_DB_MIN or nf>NOISE_FACTOR_MAX or min(fts)<FT_MULT*GBW/1e6 or W1*L1<AREA_IN_MIN: continue
    area=sum([2*ID1/idw('n',L1,0.85,g1)*L1, 2*ID3/idw('p',L3,0.15,g3)*L3, 2*ID5/idw('p',L5,0.3,g5)*L5, 2*ID5/idw('n',L7,0.3,g7)*L7, 2*ID5/idw('n',L9,0.15,g9)*L9])
    cand=(area,dict(g1=g1,L1=L1,g3=g3,L3=L3,g5=g5,L5=L5,g7=g7,L7=L7,g9=g9,L9=L9,A0=A0,nf=nf,ID1=ID1,area=area))
    if best is None or (ID1,area)<(best[1]['ID1'],best[0]): best=cand
print(best,mx,globals().get('cnt'))
p=best[1]; ID1=p['ID1']; IT=2*ID1; IB=ID1
S={}
def add(name,typ,L,vds,g,Id,role): 
    w=Id/idw(typ,L,vds,g); S[name]=dict(type=typ,W=round(w,2),L=L,gm_id=g,VDS=vds,ID_uA=Id*1e6,role=role,gm_uS=g*Id*1e6,selfgain=round(sg(typ,L,vds,g),1))
add('M1','n',p['L1'],0.85,p['g1'],IB,'input pair'); add('M2','n',p['L1'],0.85,p['g1'],IB,'input pair')
add('M3','p',p['L3'],0.15,p['g3'],IT,'PMOS source'); add('M4','p',p['L3'],0.15,p['g3'],IT,'PMOS source')
add('M5','p',p['L5'],0.3,p['g5'],IB,'PMOS cascode'); add('M6','p',p['L5'],0.3,p['g5'],IB,'PMOS cascode')
add('M7','n',p['L7'],0.3,p['g7'],IB,'NMOS cascode'); add('M8','n',p['L7'],0.3,p['g7'],IB,'NMOS cascode')
add('M9','n',p['L9'],0.15,p['g9'],IB,'NMOS mirror'); add('M10','n',p['L9'],0.15,p['g9'],IB,'NMOS mirror')
add('M0','n',p['L9'],0.3,p['g9'],IT,'tail (weak inversion)')
json.dump(dict(spec=dict(GBW=GBW,CL=CL,A0_dB_min=A0_DB_MIN,noise_factor_max=NOISE_FACTOR_MAX,ft_mult=FT_MULT,area_in_min=AREA_IN_MIN),pick=p,sizes=S),open('sizes_ota_wi_12V.json','w'),indent=1)
for k,v in S.items(): print(k,v)
