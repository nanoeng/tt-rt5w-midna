import sys,os
sys.path[:0]=['/home/claude/ihp-pdk-dev/ihp-sg13cmos5l/libs.tech/klayout/python/pycell4klayout-api/source/python','/home/claude/ihp-pdk-dev/ihp-sg13cmos5l/libs.tech/klayout/python']
import klayout.db as pya; sys.modules['pya']=pya
import sg13cmos5l_pycell_lib
# SG13CMOS5L: Metal1-4 only (TopMetal1 reserved by Tiny Tapeout). No Metal5/Via4/TopVia1/MIM.
L=dict(Activ=(1,0),Poly=(5,0),Cont=(6,0),M1=(8,0),V1=(19,0),M2=(10,0),V2=(29,0),M3=(30,0),V3=(49,0),M4=(50,0),NW=(31,0),PSD=(14,0))
ly=pya.Layout(); ly.dbu=0.001; ly.technology_name="sg13cmos5l"
LI={k:ly.layer(*v) for k,v in L.items()}
def um(x): return int(round(x*200))*5   # snap to the 5 nm manufacturing grid
def pc(name,**kw): return ly.create_cell(name,"SG13_dev",kw)
def region(cell,layer): return pya.Region(cell.begin_shapes_rec(LI[layer]))
if __name__=='__main__':
    for nm,kw in (('nmos',dict(w='6.85u',l='1u',ng=1)),('pmos',dict(w='5u',l='0.5u',ng=1)),('ptap1',dict(w='0.78u',l='0.78u')),('ntap1',dict(w='0.78u',l='0.78u')),('rhigh',dict(w='0.5u',l='10u')),('cap_cmomi',dict(w='10u',l='10u',mmin=1,mmax=4))):
        try:
            c=pc(nm,**kw); print(nm,kw,c.bbox().to_s())
            lays=set()
            for li in ly.layer_indexes():
                if not pya.Region(c.begin_shapes_rec(li)).is_empty(): lays.add(str(ly.get_info(li)))
            print('  layers',sorted(lays))
        except Exception as e: print(nm,'ERR',e)
