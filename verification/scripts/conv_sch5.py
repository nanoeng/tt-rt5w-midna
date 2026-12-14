"""Normalise generated schematic for KLayout LVS: X cards -> M/Q/R/C cards, widths snapped to 5 nm per finger, parallel MOS summed, series rhigh chains merged."""
import collections,sys
src=open('/home/claude/tt26/cmos5l/verify/tt_um_midna_cryo_ihp_sch.spice').read().splitlines()
out=[];mos=collections.OrderedDict();R=[]
hdr=[l for l in src if l.startswith('.subckt')][0]; ports=set(hdr.split()[2:])|{'VGND','VDPWR'}
for l in src:
    t=l.split()
    if not l.startswith('X') or len(t)<4: out.append(l); continue
    n=t[0][1:]; m=[x for x in t if x in('sg13_lv_nmos','sg13_lv_pmos','rhigh','npn13G2','cap_cmomi')][0]; i=t.index(m)
    nodes=t[1:i]; kv=dict(x.split('=') for x in t[i+1:])
    if m.startswith('sg13'):
        ng=int(kv.get('ng',1)); W=float(kv['w'][:-1]); wf=round(W/ng/0.005)*0.005; d,g,s,b=nodes
        key=(frozenset((d,s)),g,b,m,kv['l'])
        if key in mos: mos[key][0]+=wf*ng
        else: mos[key]=[wf*ng,'M'+n,d,g,s,b,m,kv['l']]
    elif m=='rhigh': R.append(('R'+n,nodes[0],nodes[1],float(kv['l'][:-1])))
    elif m=='npn13G2': out.append(f"Q{n} {' '.join(nodes)} npn13G2 we=70n le=900n Nx={kv['Nx']} m=1")
    else: out.append(f"C{n} {nodes[0]} {nodes[1]} cap_cmomi w={kv['w']} l={kv['l']}")
body=out[:-1]; end=out[-1]
conn=collections.Counter()
for l in body:
    t=l.split()
    if t and t[0][0] in 'QC': 
        for x in t[1:3 if t[0][0]=='C' else 3]: conn[x]+=1
for Wt,n,d,g,s,b,m,l in mos.values():
    body.append(f"{n} {d} {g} {s} {b} {m} w={Wt:.3f}u l={l}")
    for x in (d,g,s): conn[x]+=1
while True:
    deg=collections.Counter()
    for r in R: deg[r[1]]+=1; deg[r[2]]+=1
    hit=next((n for n,d in deg.items() if d==2 and conn[n]==0 and n not in ports),None)
    if not hit: break
    a=[r for r in R if hit in (r[1],r[2])]
    o1=a[0][2] if a[0][1]==hit else a[0][1]; o2=a[1][2] if a[1][1]==hit else a[1][1]
    R=[r for r in R if r not in a]+[(a[0][0],o1,o2,a[0][3]+a[1][3])]
body+= [f"{r[0]} {r[1]} {r[2]} VGND rhigh w=0.5u l={r[3]:.2f}u" for r in R]+[end]
open('/home/claude/tt26/cmos5l/verify/sch_prim3.spice','w').write('\n'.join(body)+'\n'); print(len(body),'lines; resistors',len(R))
