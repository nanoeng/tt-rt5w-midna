import re,sys,json,os
from blocks2 import *
from blocks3 import *
TW,TH=202.08,313.74
# ---------------- TT pin data (official IHP DEF) ----------------
DEF=open('/home/claude/tinytapeout/tt-support-tools/tech/ihp-sg13cmos5l/def/analog/tt_analog_1x2.def').read()
PINS={}
for m in re.finditer(r'- (\S+) \+ NET.*?\+ LAYER (\S+) \( ([-\d ]+) \) \( ([-\d ]+) \).*?\+ (?:PLACED|FIXED) \( (\d+) (\d+) \)',DEF,re.S):
    n,l,a,b,x,y=m.groups(); PINS[n]=(l,[int(v)/1000 for v in a.split()],[int(v)/1000 for v in b.split()],int(x)/1000,int(y)/1000)
uapad={i:PINS[f'ua[{i}]'][3] for i in range(8)}  # pad centre x (CMOS5L: 3.0 x 1.0 um Metal4 pad, centre y 0.5)
TOP=ly.create_cell('tt_um_midna_cryo_ihp')
def tbox(l,x0,y0,x1,y1): TOP.shapes(LI[l]).insert(pya.Box(um(x0),um(y0),um(x1),um(y1)))
def text(layer,x,y,s): TOP.shapes(ly.layer(*layer)).insert(pya.Text(s,um(x),um(y)))
# ---------------- blocks ----------------
ota=build('ota',ota_block_rows(),OTA_PORTS)
cmpb=build('cmp',cmp_rows(),CMP_PORTS)
dac=build('dac',dac_rows(int(os.environ.get('DACN','5'))),DAC_PORTS)
Y0=40.0
# 1.2 V sizing made the OTA 135 um wide: row 1 = OTA + DAC; the comparator sits in the free band above the OTA
place={'ota':(14.0,Y0,ota)}
place['dac']=(14.0+ota['w']+8+float(os.environ.get('DACX','0')),Y0,dac)
place['cmp']=(float(os.environ.get('CMPX','90')),Y0+ota['h']+float(os.environ.get('CMPDY','9')),cmpb)
H1=max(b['h'] for b in (ota,dac))
Y2=Y0+H1+26
ptsb=build('pts',pts_rows(),PTS_PORTS); dswb=build('dsw',dsw_rows(),DSW_PORTS)
place['pts']=(14.0,Y2,ptsb)
Y3=Y2+ptsb['h']+2.0+2.2*2+1.5
place['dsw']=(14.0+float(os.environ.get('DSWX','2')),Y3,dswb)
for n,(x,y,b) in place.items():
    TOP.insert(pya.CellInstArray(b['cell'].cell_index(),pya.Trans(um(x),um(y))))
    print(n,'at',round(x,1),round(y,1),'size',round(b['w'],1),round(b['h'],1),'right edge',round(x+b['w'],1))
def sp(blk,net):
    x,y,b=place[blk]; s=b['spine'][net]; return x+s[0],y+s[1],y+s[2]
def m4v(x,ya,yb): box(TOP,'M4',x-0.15,min(ya,yb),x+0.15,max(ya,yb))
def m5h(y,xa,xb): box(TOP,'M3',min(xa,xb),y-0.15,max(xa,xb),y+0.15)
def v4(x,y): via(TOP,x,y,'M3')
lanes=[]   # (x, ya, yb) for conflict-free assertion of M4 verticals
# ---------------- bottom channel: analog nets -> ua pads ----------------
tracks={'inn':10.0,'out':18.4,'vref':26.0,'c1':30.0,'dout':34.0,'c2':36.4}
ua={'inn':0,'vref':1,'out':2,'c1':3,'dout':4,'c2':5}
srcs={'inn':[('ota','inn'),('dsw','inn')],'vref':[('ota','inp'),('cmp','inn')],'out':[('ota','out'),('cmp','inp')],'c1':[('pts','c1')],'dout':[('dac','dout'),('dsw','dout')],'c2':[('pts','c2')]}
for net,yt in tracks.items():
    xs=[]
    for blk,pn in srcs[net]:
        x,ylo,yhi=sp(blk,pn); 
        m4v(x,yt,ylo+0.0); lanes.append((net,x,yt,ylo)); v4(x,yt); xs.append(x)
    xp=uapad[ua[net]]
    xs.append(xp); m5h(yt,min(xs),max(xs)); v4(xp,yt); m4v(xp,0.5,yt); lanes.append((net,xp,0.5,yt))
    # pad: Metal4 3.0 x 1.0 um pad drawn below from the DEF; router M4 lands directly on it
# cap: Cf = cap_cmomi 10x10 um, M1-M4, feed=double (PyCell annotates C=100.153 fF).  Left M4 spine = out, right M4 spine = inn.
cc=pc('cap_cmomi',w='10u',l='10u',mmin=1,mmax=4); CX,CY=176.0,tracks['out']
TOP.insert(pya.CellInstArray(cc.cell_index(),pya.Trans(um(CX),um(CY))))
xl=CX-5.52-1.0                                   # via landing outside the cap bbox (cap uses M1-M3 over its whole area)
m5h(tracks['out'],min(sp('ota','out')[0],xl),xl); v4(xl,CY)
box(TOP,'M4',xl-0.15,CY-0.15,CX-5.52+0.30,CY+0.15)                      # M4 stub into the left spine (out)
box(TOP,'M4',CX+5.52-0.30,CY-0.15,uapad[0]+0.15,CY+0.15)                # M4 from the right spine (inn) to the ua0 pad column
m4v(uapad[0],0.5,CY); lanes.append(('inn',uapad[0],0.5,CY))
# ---------------- top channels ----------------
def top_tracks(y_start,items):
    y=y_start
    for it in items:
        yield y,it; y+=0.8
# row1 top
y1=Y0+H1+1.5+2.2*5+1.0
top_nets=[]  # (net, [(blk,port)], target)
tgt={}
for i in range(6): tgt[f's{i}']=PINS[f'ui_in[{i}]'][3]
tgt['rst']=PINS['ui_in[6]'][3]; tgt['clk']=PINS['ui_in[7]'][3]; tgt['op']=PINS['uo_out[0]'][3]
row1=[('rst',[('ota','rst')]),('clk',[('cmp','clk')]),('op',[('cmp','op')])]+[(f's{i}',[('dac',f's{i}')]) for i in range(6)]
import random
def lanes_of(order):
    L=[]
    for k,(net,lst) in enumerate(order):
        yt=y1+0.8*k
        for blk,pn in lst:
            x,ylo,yhi=sp(blk,pn); L.append((net,x,yhi,yt))
        L.append((net,tgt[net],yt,TH))
    return L
def nconf(L):
    c=0
    for i,(n1,x1,a1,b1) in enumerate(L):
        for (n2,x2,a2,b2) in L[i+1:]:
            if n1!=n2 and abs(x1-x2)<0.8 and min(max(a1,b1),max(a2,b2))>max(min(a1,b1),min(a2,b2)): c+=1
    return c
random.seed(3); best=None
for t in range(4000):
    o=row1[:]; random.shuffle(o); c=nconf(lanes_of(o))
    if best is None or c<best[0]: best=(c,o[:])
    if c==0: break
print('track-order search conflicts',best[0]); row1=best[1]
for yt,(net,lst) in top_tracks(y1,row1):
    xs=[]
    for blk,pn in lst:
        x,ylo,yhi=sp(blk,pn); m4v(x,yhi,yt); lanes.append((net,x,yhi,yt)); v4(x,yt); xs.append(x)
    xp=tgt[net]; xs.append(xp); m5h(yt,min(xs),max(xs)); v4(xp,yt); m4v(xp,yt,TH-0.5); lanes.append((net,xp,yt,TH))
# power: per block vdd/gnd up -> M5 tracks -> stripes
yp=Y0+H1+1.5
STR={'vdd':(1.0,2.2),'gnd':(6.0,7.2)}
def power(blk,ytrack):
    for k,(net) in enumerate(('vdd','gnd')):
        pass
PW={('ota','vdd'):0,('ota','gnd'):1,('cmp','vdd'):2,('cmp','gnd'):3,('dac','gnd'):4}
for blk,ytop in (('ota',yp),('cmp',yp),('dac',yp)):
    for k,net in enumerate(('vdd','gnd')):
        if net not in place[blk][2]['spine']: continue
        x,ylo,yhi=sp(blk,net); yt=ytop+2.2*PW[(blk,net)]; m4v(x,yhi,yt); lanes.append((net+blk,x,yhi,yt)); v4(x,yt)
        xs=STR[net][1]; m5h(yt,xs,x)
        box(TOP,'M3',xs-0.6,yt-0.8,xs+0.6,yt+0.8)
        for dy in (-0.45,0.45): box(TOP,'V3',xs-0.095,yt+dy-0.095,xs+0.095,yt+dy+0.095)
yp2=place['pts'][1]+ptsb['h']+2.0
for k,net in enumerate(('vdd','gnd')):
    x,ylo,yhi=sp('pts',net); yt=yp2+2.2*k; m4v(x,yhi,yt); lanes.append((net+'pts',x,yhi,yt)); v4(x,yt)
    xs=STR[net][1]; m5h(yt,xs,x); box(TOP,'M3',xs-0.6,yt-0.8,xs+0.6,yt+0.8)
    for dy in (-0.45,0.45): box(TOP,'V3',xs-0.095,yt+dy-0.095,xs+0.095,yt+dy+0.095)

# ---------------- row-3 (ptc, dsw) power + digital ----------------
yp3=Y3+dswb['h']+2.0
k=0
for blk in ('dsw',):
    for net in ('vdd','gnd'):
        x,ylo,yhi=sp(blk,net); yt=yp3+2.2*k; k+=1; m4v(x,yhi,yt); lanes.append((net+blk,x,yhi,yt)); v4(x,yt)
        xs=STR[net][1]; m5h(yt,xs,x); box(TOP,'M3',xs-0.6,yt-0.8,xs+0.6,yt+0.8)
        for dy in (-0.45,0.45): box(TOP,'V3',xs-0.095,yt+dy-0.095,xs+0.095,yt+dy+0.095)
yd3=yp3+2.2*4+1.0
for kk,(net,blk,port,pin) in enumerate((('op2','pts','op2','uo_out[1]'),('chop','pts','chop','uio_in[0]'),('clk2','pts','clk2','uio_in[2]'),('ref_en','dsw','ref_en','uio_in[1]'))):
    yt=yd3+0.8*kk; x,ylo,yhi=sp(blk,port); xp=PINS[pin][3]
    m4v(x,yhi,yt); lanes.append((net,x,yhi,yt)); v4(x,yt); m5h(yt,min(x,xp),max(x,xp)); v4(xp,yt); m4v(xp,yt,TH-0.5); lanes.append((net,xp,yt,TH))
# stripes (Metal4; TopMetal1 is reserved by Tiny Tapeout for the chip power grid)
for name,x in (('VDPWR',1.0),('VGND',6.0)):
    tbox('M4',x,5,x+2.4,308); text((50,25),x+1.2,150,name)
# ua pads: Metal4 3.0 x 1.0 um from the official DEF
def pinbox(l,x0,y0,x1,y1): TOP.shapes(ly.layer(*l)).insert(pya.Box(um(x0),um(y0),um(x1),um(y1)))
for i in range(8):
    l,a,b,x,y=PINS[f'ua[{i}]']
    tbox('M4',x+a[0],y+a[1],x+b[0],y+b[1]); pinbox((50,2),x+a[0],y+a[1],x+b[0],y+b[1])
    text((50,25),x,y,f'ua[{i}]')
for name,x in (('VDPWR',1.0),('VGND',6.0)): pinbox((50,2),x,5,x+2.4,308)
# digital pins as M4 pin stubs + labels
for n,(l,a,b,x,y) in PINS.items():
    if n.startswith('ua'): continue
    tbox('M4',x+a[0],y+a[1],x+b[0],y+b[1]); pinbox((50,2),x+a[0],y+a[1],x+b[0],y+b[1]); text((50,25),x,y,n)
tbox('M4',0,0,0.01,0.01) if False else None
TOP.shapes(ly.layer(189,4)).insert(pya.Box(0,0,um(TW),um(TH)))
# lane assertion: same-x-different-net overlap on M4
bad=[]
for i,(n1,x1,a1,b1) in enumerate(lanes):
    for (n2,x2,a2,b2) in lanes[i+1:]:
        if n1!=n2 and abs(x1-x2)<0.8 and min(max(a1,b1),max(a2,b2))>max(min(a1,b1),min(a2,b2)): bad.append((n1,n2,round(x1,2),round(x2,2)))
print('lane conflicts at construction:',bad)
ly.write('/home/claude/tt26/cmos5l/layout6/tt_um_midna_cryo_ihp.gds'); print('written; bbox',TOP.bbox().to_s())
for n,(x,y,b) in place.items(): print(n,{k:(round(x+v[0],2),round(y+v[1],1),round(y+v[2],1)) for k,v in b['spine'].items()})
