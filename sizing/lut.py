"""Murmann/Jespers-style lookup tables from IHP PSP103 (sg13_lv_*): gm/Id, Id/W, gm/gds, gm/Cgg (fT) vs (L, VGS, VDS)."""
from ngs import *
import json,sys
VDD=1.2
STEP=0.005; VGS=np.round(np.arange(0.05,0.951,STEP),3)
SUB=slice(None,None,5)
def hdr(typ,L,T,corner):
    sub='sg13_lv_nmos' if typ=='n' else 'sg13_lv_pmos'
    dev=f'XM1 d g 0 0 {sub} w=10u l={L}u ng=4' if typ=='n' else f'XM1 d g s s {sub} w=10u l={L}u ng=4'
    return f".lib {P}/models/cornerMOSlv.lib mos_{corner}\n.temp {T}\n",dev
def simdc(typ,L,vdd_d,T,corner,tag):
    h,dev=hdr(typ,L,T,corner)
    if typ=='n': srcs=f'Vd d 0 {vdd_d}\nVg g 0 0.3'; a,b=0.05,0.95
    else: srcs=f'Vs s 0 {VDD}\nVd d 0 {round(VDD-vdd_d,4)}\nVg g 0 {VDD-0.3}'; a,b=round(VDD-0.05,3),round(VDD-0.95,3)
    deck=h+srcs+'\n'+dev+f"\n.control\nset ngbehavior=hsa\ndc Vg {a} {b} {STEP if typ=='n' else -STEP}\nwrdata {{out}} i(Vd)\n.endc\n.end"
    d,_=run(deck,None,tag); return np.abs(d[:,1])
def lut(typ,L,vds,T=27,corner='tt'):
    # vds: |VDS| magnitude
    i0=simdc(typ,L,vds if typ=='n' else vds,T,corner,f'a{typ}')
    # for pmos: drain at VDD-vds => |VDS|=vds ; second run Vds+5mV
    i1=simdc(typ,L,vds+0.005,T,corner,f'b{typ}')
    vgs=VGS[:len(i0)]
    gm=np.gradient(i0,STEP); gd=np.abs(i1-i0)/0.005
    # cgg from ac at selected vgs points (every 5th)
    sel=vgs[SUB]
    h,dev=hdr(typ,L,T,corner)
    srcs=(f'Vd d 0 {vds}\nVg g 0 0.3 ac 1' if typ=='n' else f'Vs s 0 {VDD}\nVd d 0 {round(VDD-vds,4)}\nVg g 0 {VDD-0.3} ac 1')
    vgl=' '.join(str(v if typ=='n' else round(VDD-v,3)) for v in sel)
    deck=h+srcs+'\n'+dev+f"\n.control\nset ngbehavior=hsa\nset appendwrite\nforeach v {vgl}\n  alter Vg dc = $v\n  ac lin 1 1meg 1meg\n  wrdata {{out}} abs(imag(i(Vg)))/(2*pi*1meg)\nend\n.endc\n.end"
    f='/tmp/cg.cir'; o='/tmp/cg.dat'
    if os.path.exists(o): os.remove(o)
    open(f,'w').write(deck.replace('{out}',o))
    env=dict(os.environ,SPICE_LIB_DIR='/home/claude/ngs/inst/share/ngspice')
    subprocess.run([NG,'-b',f],capture_output=True,text=True,cwd='/home/claude/tt26/cmos5l/gmid',env=env)
    cg=np.loadtxt(o)[:,1] if os.path.exists(o) else np.full(len(sel),np.nan)
    W=10.0
    idv=i0[SUB]; gmv=gm[SUB]; gdv=gd[SUB]
    return dict(vgs=sel.tolist(),id_w=(idv/W).tolist(),gm_id=(gmv/idv).tolist(),gm_gds=(gmv/np.maximum(gdv,1e-15)).tolist(),
                ft_MHz=(gmv/(2*np.pi*np.maximum(cg[:len(gmv)],1e-21))/1e6).tolist(),cgg_fF_um=(cg[:len(gmv)]/W*1e15).tolist())
if __name__=='__main__':
    out={}
    for typ in 'np':
        for L in (0.13,0.25,0.5,1.0,2.0,4.0):
            for vds in (0.15,0.3,0.6,0.85):
                out[f'{typ}_L{L}_V{vds}']=lut(typ,L,vds)
        print(typ,'done',flush=True)
    json.dump(out,open('lut_c5l_12V.json','w'))
