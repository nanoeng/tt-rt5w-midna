import subprocess,os,numpy as np,itertools,json
NG='/home/claude/ngs/inst/bin/ngspice'
M='/home/claude/ihp-pdk-dev/ihp-sg13cmos5l/libs.tech/ngspice/models'
def meas(kind,w,l,mmin,mmax,feed='double'):
    extra=f' feed={feed}' if kind=='cmomi' else ''
    res={}
    for nm,(a,b) in {'y11':(1,0),'y21':(0,1)}.items(): pass
    deck=f""".include {M}/cap_{kind}.lib
Vp p 0 0 ac 1
Vm m 0 0 ac 0
X1 p m cap_{kind} w={w}u l={l}u mmin={mmin} mmax={mmax}{extra}
.control
set ngbehavior=hsa
ac lin 1 1meg 1meg
let y11=-i(Vp)/1
let y21=-i(Vm)/1
print imag(i(Vp))/(2*3.14159265*1meg) imag(i(Vm))/(2*3.14159265*1meg)
.endc
.end"""
    open('t.cir','w').write(deck)
    r=subprocess.run([NG,'-b','t.cir'],capture_output=True,text=True,cwd='.')
    out=r.stdout
    import re
    nums=re.findall(r'=\s*([-+0-9.eE]+)\s+([-+0-9.eE]+)',out)
    if not nums: return None,out[-400:]
    ip,im=map(float,nums[-1])   # i(Vp)/(w): current INTO source-> Vp supplies -i
    return (-ip, im),None
for kind in ('cmomi','cmomf'):
    for (mmin,mmax) in ((1,4),(2,4),(3,4)):
        for s in (5,8,10):
            r,err=meas(kind,s,s,mmin,mmax)
            if r is None: print(kind,mmin,mmax,s,'ERR',err); continue
            c11,c21=r[0],r[1]
            print(f"{kind} M{mmin}-M{mmax} {s}x{s}um  C11={c11*1e15:8.2f} fF  C21(coupling)={c21*1e15:8.2f} fF  area={s*s} um2")
