import klayout.db as db,glob,sys
l=db.LayoutVsSchematic(); l.read(glob.glob(sys.argv[1]+'/*.lvsdb')[0]); x=l.xref()
nn=lambda o: o.expanded_name() if o else None
for cp in x.each_circuit_pair():
    print('circuit',int(cp.status()))
    for p in x.each_net_pair(cp):
        if int(p.status())!=1: print(' net',int(p.status()),nn(p.first()),'|',nn(p.second()))
    for p in x.each_device_pair(cp):
        if int(p.status())!=1: print(' dev',int(p.status()),nn(p.first()),'|',nn(p.second()))
    for p in x.each_pin_pair(cp):
        if int(p.status())!=1: print(' pin',int(p.status()),p.first().expanded_name() if p.first() else None,'|',p.second().expanded_name() if p.second() else None)
