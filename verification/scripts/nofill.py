"""PyCell NoMetFiller (160/0) -> Metal1..4 .nofill (x/23), drop HeatTrans 51/0 and 160/0.
TT's precheck rejects 160/0 and 51/0 but accepts Metal1-4.nofill; the IHP metal filler (sg13cmos5l_filler_Metal.lym)
excludes Metal<n>_nofill exactly like NoMetFiller, so the MOM-cap keep-out survives in the submitted GDS."""
import sys, klayout.db as db
src,dst=sys.argv[1:3]
ly=db.Layout(); ly.read(src); nf=[ly.layer(l,23) for l in (8,10,30,50)]
l160=ly.find_layer(160,0); l51=ly.find_layer(51,0); n=0
for c in ly.each_cell():
    if l160 is not None:
        for s in list(c.shapes(l160).each()):
            for t in nf: c.shapes(t).insert(s); n+=1
        c.shapes(l160).clear()
    if l51 is not None: c.shapes(l51).clear()
o=db.SaveLayoutOptions(); o.format='GDS2'; o.write_context_info=False; ly.write(dst,o); print('nofill shapes added',n)
