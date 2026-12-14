import sys; sys.path.insert(0,'/home/claude/tt26/cmos5l/layout5')
from blocks2 import *
from blocks3 import *
PORTMAP={ # block -> {local net: global net}
 'ota':{'inn':'ua[0]','inp':'ua[1]','out':'ua[2]','rst':'ui_in[6]','vdd':'VDPWR','gnd':'VGND'},
 'cmp':{'inn':'ua[1]','inp':'ua[2]','clk':'ui_in[7]','op':'uo_out[0]','vdd':'VDPWR','gnd':'VGND'},
 'dac':{'dout':'ua[4]','gnd':'VGND',**{f's{i}':f'ui_in[{i}]' for i in range(6)}},
 'pts':{'c1':'ua[3]','c2':'ua[5]','clk2':'uio_in[2]','chop':'uio_in[0]','op2':'uo_out[1]','vdd':'VDPWR','gnd':'VGND'},
 'dsw':{'dout':'ua[4]','inn':'ua[0]','ref_en':'uio_in[1]','vdd':'VDPWR','gnd':'VGND'}}
BL={'ota':ota_block_rows(),'cmp':cmp_rows(),'dac':dac_rows(),'pts':pts_rows(),'dsw':dsw_rows()}
L=['* schematic generated from the same block definitions as the layout generator','.subckt tt_um_midna_cryo_ihp '+' '.join(['ua[0]','ua[1]','ua[2]','ua[3]','ua[4]','ua[5]']+[f'ui_in[{i}]' for i in range(8)]+['uo_out[0]','uo_out[1]','uio_in[0]','uio_in[1]','uio_in[2]','VDPWR','VGND'])]
for blk,rows in BL.items():
    pm=PORTMAP[blk]; g=lambda n: pm.get(n,f'{blk}_{n}')
    seen=set()
    for r in rows:
        for d in r:
            if d['kind']=='mos':
                if d['parent'] in seen: continue
                seen.add(d['parent']); b='VDPWR' if d['t']=='p' else 'VGND'
                L.append(f"X{blk}_{d['parent']} {g(d['d'])} {g(d['g'])} {g(d['s'])} {b} sg13_lv_{'nmos' if d['t']=='n' else 'pmos'} w={d['Wtot']}u l={d['L']}u ng={d['k']}")
            elif d['kind']=='cust':
                sp=d['spice']
                if sp[0]=='rhigh':
                    nn=sp[3]; nodes=[g(sp[1])]+[f"{blk}_{d['name']}_n{k}" for k in range(1,nn)]+[g(sp[2])]
                    for k in range(nn): L.append(f"X{blk}_{d['name']}_{k} {nodes[k]} {nodes[k+1]} VGND rhigh w=0.5u l={sp[4]}u")
                else: L.append(f"X{blk}_{d['name']} {g(sp[1])} {g(sp[1])} {g(sp[2])} VGND npn13G2 Nx={sp[3]}")
L.append('Xcmim ua[0] ua[2] cap_cmomi w=10u l=10u')
L.append('.ends')
open('/home/claude/tt26/cmos5l/verify/tt_um_midna_cryo_ihp_sch.spice','w').write('\n'.join(L)+'\n'); print(len(L),'lines')
