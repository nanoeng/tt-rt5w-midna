import sys,klayout.db as db
src,dst=sys.argv[1],sys.argv[2]; kill=[tuple(map(int,a.split('/'))) for a in sys.argv[3:]]
ly=db.Layout(); ly.read(src)
n=0
for (l,d) in kill:
    li=ly.find_layer(l,d)
    if li is not None:
        for c in ly.each_cell():
            n+=c.shapes(li).size(); c.shapes(li).clear()
o=db.SaveLayoutOptions(); o.format='GDS2'; o.write_context_info=False
ly.write(dst,o); print('removed',n,'shapes on',kill)
