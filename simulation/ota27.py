from ngs import *
import json
G=json.load(open('/home/claude/tt26/cmos5l/sim27/gmid_tt27.json'))
def width(typ,L,gmid,Id):
    t=G[f'{typ}_L{L}']; g=np.array(t['gmid']); i=np.array(t['id_per_w'])
    o=np.argsort(g); return Id/np.interp(gmid,g[o],i[o])   # um
import json as _j
_S=_j.load(open('/home/claude/tt26/cmos5l/gmid/sizes_ota.json'))['sizes']
IT=_S['M0']['ID_uA']*1e-6; IB=IT/2
SPEC={k:(v['type'],v['L'],v['gm_id'],v['ID_uA']*1e-6) for k,v in _S.items()}
SIZES={k:(v['W'],v['L']) for k,v in _S.items()}
def ng_for(w): return max(2,int(np.ceil(w/5.0/2))*2)
def mos(name,d,g,s,b,key,mm):
    w,L=SIZES[key]; t='sg13_lv_nmos' if SPEC[key][0]=='n' else 'sg13_lv_pmos'
    return f'X{name} {d} {g} {s} {b} {t} w={w}u l={L}u ng={ng_for(w)} mm_ok={mm}'
def ota_core(mm=0):
    L=[]
    L.append(mos('M0','tail','vbn','0','0','M0',mm))
    L.append(mos('M1','x1','inp','tail','0','M1',mm)); L.append(mos('M2','x2','inn','tail','0','M2',mm))
    L.append(mos('M3','x1','vbp','vdd','vdd','M3',mm)); L.append(mos('M4','x2','vbp','vdd','vdd','M4',mm))
    L.append(mos('M5','a','vcp','x1','vdd','M5',mm)); L.append(mos('M6','out','vcp','x2','vdd','M6',mm))
    L.append(mos('M7','a','vcn','m1','0','M7',mm)); L.append(mos('M8','out','vcn','m2','0','M8',mm))
    L.append(mos('M9','m1','a','0','0','M9',mm)); L.append(mos('M10','m2','a','0','0','M10',mm))
    return '\n'.join(L)
BR=json.load(open('/home/claude/tt26/cmos5l/sim27/bias_res.json'))
def bias(mm=0,ideal=False,bj=None):
    """on-chip bias: rhigh resistor feeding diode-connected replicas (stacked replicas make vcn/vcp: no ideal offset sources)"""
    B=bj or BR
    r=lambda nm,a,b_,k: f"X{nm} {a} {b_} 0 rhigh w=0.5u l={B[k]['l_total']}u"
    if ideal: src=[f'Ibn vdd vbn {IT}',f'Ibp vbp 0 {IT}',f'Icn vdd vcn {IB}',f'Icp vcp 0 {IB}']
    else: src=[r('Rbn','vdd','vbn','Rbn'),r('Rbp','vbp','0','Rbp'),r('Rcn','vdd','vcn','Rcn'),r('Rcp','vcp','0','Rcp')]
    L=src+[mos('Mrn','vbn','vbn','0','0','M0',mm),mos('Mrp','vbp','vbp','vdd','vdd','M3',mm),
       mos('Mcn','vcn','vcn','sn','0','M7',mm),mos('Mrn9','sn','sn','0','0','M9',mm),
       mos('Mcp','vcp','vcp','sp','vdd','M5',mm),mos('Mrp3','sp','sp','vdd','vdd','M3',mm)]
    return '\n'.join(L)
if __name__=='__main__':
    for k,v in SIZES.items(): print(k,v,ng_for(v[0]))
