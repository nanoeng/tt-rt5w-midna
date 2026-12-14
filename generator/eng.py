"""Block layout engine: IHP PyCell MOS devices in rows + own channel router (M2 stubs, M3 tracks, M4 spines)."""
from pdev import *
import math
CNT=0
def box(cell,layer,x0,y0,x1,y1): cell.shapes(LI[layer]).insert(pya.Box(um(x0),um(y0),um(x1),um(y1)))
def sn(v): return round(v/0.005)*0.005
def pad(cell,layer,x,y,s=0.30):
    x,y=sn(x),sn(y); box(cell,layer,x-s/2,y-s/2,x+s/2,y+s/2)
def via(cell,x,y,lo):
    x,y=sn(x),sn(y); n=int(lo[1]); vl={1:'V1',2:'V2',3:'V3',4:'V4'}[n]
    box(cell,vl,x-0.095,y-0.095,x+0.095,y+0.095)
    for m in (n,n+1):
        if m==2: box(cell,'M2',x-0.10,y-0.15,x+0.10,y+0.15)
        else: pad(cell,f'M{m}',x,y,0.30)
def wire(cell,layer,x0,y0,x1,y1,w=0.30):
    x0,y0,x1,y1=sn(x0),sn(y0),sn(x1),sn(y1)
    if abs(x1-x0)>=abs(y1-y0): box(cell,layer,min(x0,x1)-w/2,y0-w/2,max(x0,x1)+w/2,y0+w/2)
    else: box(cell,layer,x0-w/2,min(y0,y1)-w/2,x0+w/2,max(y0,y1)+w/2)
MAXF=6.0
def mos(name,typ,W,L,d,g,s,b=None):
    """returns list of finger devices (parallel split when W>MAXF)"""
    k=max(1,math.ceil(W/MAXF)); w=round(round(W/k/0.005)*0.005,3)
    return [dict(kind='mos',name=f'{name}_{i}' if k>1 else name,t=typ,W=w,L=L,d=d,g=g,s=s,parent=name,Wtot=W,k=k) for i in range(k)]
def cust(name,cell,w,h,terms,ox=0.0,oy=0.0,trans=None):
    """custom pcell wrapper; terms: [(net,dx,dy,level)] relative to lower-left of (w,h) box; level 'M1' (M1 pad exists) or 'M2' (M2 shape exists)"""
    return dict(kind='cust',name=name,cell=cell,w=w,h=h,terms=terms,ox=ox,oy=oy,trans=trans)
def tap(typ,net): return dict(kind='tap',t=typ,net=net)
def build(name,rows,ports,PITCH=0.8,GAP=2.0):
    """ports: {net:'up'|'down'} nets brought out on M4 spine to block top/bottom"""
    TOP=ly.create_cell(name)
    rowgeo=[]
    for names in rows:
        x=0.0; maxh=0.0; items=[]
        lastx=0.0; names2=[]
        for dv in names:
            names2.append(dv)
        names=names2
        for dv in names:
            if dv['kind']=='mos' and x-lastx>22.0:
                tp=tap(dv['t'],'vdd' if dv['t']=='p' else 'gnd'); c=pc('ntap1' if tp['t']=='p' else 'ptap1',w='0.78u',l='0.78u'); items.append((tp,c,x)); x+=0.78+GAP; lastx=x
            if dv['kind']=='tap': lastx=x
            if dv['kind']=='cust':
                items.append((dv,dv['cell'],x)); x+=dv['w']+GAP; maxh=max(maxh,dv['h']); continue
            if dv['kind']=='tap':
                c=pc('ntap1' if dv['t']=='p' else 'ptap1',w='0.78u',l='0.78u'); items.append((dv,c,x)); x+=0.78+GAP; maxh=max(maxh,0.8)
            else:
                c=pc('nmos' if dv['t']=='n' else 'pmos',w=f"{dv['W']}u",l=f"{dv['L']}u",ng=1)
                items.append((dv,c,x)); x+=dv['L']+0.38+0.14+GAP+(0.62 if dv['t']=='p' else 0); maxh=max(maxh,dv['W']+0.6)
        rowgeo.append((items,x,maxh))
    term_by_row=[]
    for r,(items,xend,maxh) in enumerate(rowgeo):
        T=[]
        for dv,c,x0 in items:
            if dv['kind']=='cust':
                for net,dx,dy,lev in dv['terms']: T.append((net,x0+dx,'C'+lev,dy,dv))
                continue
            if dv['kind']=='tap': T.append((dv['net'],x0+0.39,'tap',0.0,dv)); continue
            w,l=dv['W'],dv['L']
            xg=x0+0.34+l/2
            if l<0.45: xg=x0+0.07+l+0.38+0.08+0.45
            T+= [(dv['s'],x0+0.15,'S',w,dv),(dv['d'],x0+0.07+l+0.38+0.08,'D',w,dv),(dv['g'],xg,'G',w,dv)]
        term_by_row.append(T)
    nets_rows={}
    for r,T in enumerate(term_by_row):
        for net,xx,kind,w,dv in T: nets_rows.setdefault(net,set()).add(r)
    allnets=sorted(nets_rows)
    spine_nets=[n for n in allnets if len(nets_rows[n])>1 or n in ports]
    maxx=max(rg[1] for rg in rowgeo); spine_x={n:maxx+1.5+0.9*i for i,n in enumerate(spine_nets)}
    chan=[]
    for r,T in enumerate(term_by_row):
        segs={}
        for net,xx,kind,w,dv in T:
            a,b=segs.get(net,(1e9,-1e9)); segs[net]=(min(a,xx),max(b,xx))
        for n in segs:
            if n in spine_x: a,b=segs[n]; segs[n]=(a,max(b,spine_x[n]))
        tracks=[]; assign={}
        for n,(a,b) in sorted(segs.items(),key=lambda kv:kv[1][0]):
            for ti,ends in enumerate(tracks):
                if a>ends+0.6: tracks[ti]=b; assign[n]=ti; break
            else: tracks.append(b); assign[n]=len(tracks)-1
        chan.append((assign,len(tracks),segs))
    y=0.8; rowy=[]; tracky=[]
    for r,(items,xend,maxh) in enumerate(rowgeo):
        rowy.append(y); ch0=y+maxh+1.0
        tracky.append({n:ch0+PITCH*ti for n,ti in chan[r][0].items()}); y=ch0+PITCH*chan[r][1]+1.5
    HEIGHT=y
    for r,(items,xend,maxh) in enumerate(rowgeo):
        ry=rowy[r]
        isp=any((d.get('t')=='p') for d,_,_ in items if d['kind'] in ('mos','tap'))
        if isp: box(TOP,'NW',-1.5,ry-1.5,rowgeo[r][1]-GAP+1.5,ry+maxh+2.0)
        for dv,c,x0 in items:
            if dv['kind']=='cust':
                tr=dv['trans'] or pya.Trans(0,False,0,0)
                TOP.insert(pya.CellInstArray(c.cell_index(),pya.Trans(tr.rot,tr.is_mirror(),um(x0+dv['ox']),um(ry+dv['oy'])))); continue
            TOP.insert(pya.CellInstArray(c.cell_index(),pya.Trans(um(x0),um(ry))))
            if dv['kind']=='tap': continue
            w,l=dv['W'],dv['L']; cx=x0+0.34+l/2; yt=ry+w
            gy=0.42
            pw=max(l,0.30); box(TOP,'Poly',cx-pw/2,yt+0.1,cx+pw/2,yt+gy+0.2)
            box(TOP,'Cont',cx-0.08,yt+gy-0.08,cx+0.08,yt+gy+0.08); pad(TOP,'M1',cx,yt+gy,0.26)
            if l<0.45: box(TOP,'M1',cx-0.13,yt+gy-0.13,x0+0.07+l+0.38+0.08+0.45+0.13,yt+gy+0.13)
        for net,xx,kind,w,dv in term_by_row[r]:
            ty=tracky[r][net]
            if kind=='CM2':
                yv=ry+w; wire(TOP,'M2',xx,yv,xx,ty,0.20); via(TOP,xx,ty,'M2'); continue
            if kind=='CM1':
                yv=ry+w; box(TOP,'M1',xx-0.23,yv-0.23,xx+0.23,yv+0.23); via(TOP,xx,yv,'M1'); wire(TOP,'M2',xx,yv,xx,ty,0.20); via(TOP,xx,ty,'M2'); continue
            yv= ry+w+0.42 if kind=='G' else (ry+0.40 if kind=='tap' else (ry+w-0.30 if w>=0.9 else ry+w/2))
            pad(TOP,'M1',xx,yv,0.29); via(TOP,xx,yv,'M1'); wire(TOP,'M2',xx,yv,xx,ty,0.20); via(TOP,xx,ty,'M2')
        bytrack={}
        for net,xx,kind,w,dv in term_by_row[r]: bytrack.setdefault(net,[]).append(xx)
        for net,xs in bytrack.items():
            xs=sorted(xs)
            for a,b in zip(xs,xs[1:]):
                if b-a<0.7: box(TOP,'M2',a-0.13,tracky[r][net]-0.13,b+0.13,tracky[r][net]+0.13)
        assign,ntr,segs=chan[r]
        for n,(a,b) in segs.items():
            ty=tracky[r][n]; wire(TOP,'M3',a,ty,b,ty)
            if n in spine_x: via(TOP,spine_x[n],ty,'M3')
    sp={}
    for n,sx in spine_x.items():
        ys=[tracky[r][n] for r in nets_rows[n]]; lo,hi=min(ys),max(ys)
        if ports.get(n)=='up': hi=HEIGHT+0.4
        if ports.get(n)=='down': lo=-0.4
        wire(TOP,'M4',sx,lo,sx,hi); sp[n]=(sx,lo,hi)
        TOP.shapes(ly.layer(50,25)).insert(pya.Text(f'{name}_{n}' if False else n,um(sx),um((lo+hi)/2)))
    W=max(sx for sx in spine_x.values())+0.5 if spine_x else maxx
    return dict(cell=TOP,w=W,h=HEIGHT,spine=sp,rows=len(rows))
def spice(name,rows,ports):
    """subckt text; parallel fingers merged back to parent device"""
    lines=[]; seen=set()
    for r in rows:
        for dv in r:
            if dv['kind']!='mos' or dv['parent'] in seen: continue
            seen.add(dv['parent'])
            b='vdd' if dv['t']=='p' else 'gnd'
            lines.append(f"X{dv['parent']} {dv['d']} {dv['g']} {dv['s']} {b} sg13_lv_{'nmos' if dv['t']=='n' else 'pmos'} w={dv['Wtot']}u l={dv['L']}u ng={dv['k']}")
    return lines
