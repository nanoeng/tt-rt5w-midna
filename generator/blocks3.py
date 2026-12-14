import json
from eng import *
from blocks2 import rhigh_dev
M=json.load(open('/home/claude/tt26/cmos5l/gmid/sizes_misc.json'))
PT=json.load(open('/home/claude/tt26/cmos5l/sim27/ptat_trip.json'))
def tg(name,a,b,gn,gp,pn=True):
    return mos(name+'n','n',M['tg_n']['W'],M['tg_n']['L'],a,gn,b), mos(name+'p','p',M['tg_p']['W'],M['tg_p']['L'],a,gp,b)
def inv(name,i,o):
    return mos(name+'n','n',M['inv_n']['W'],M['inv_n']['L'],o,i,'gnd'), mos(name+'p','p',M['inv_p']['W'],M['inv_p']['L'],o,i,'vdd')
def ptc_rows():
    i=M['cmp_in']; ln=M['cmp_latch_n']; lp=M['cmp_latch_p']; t=M['cmp_tail']; pr=M['cmp_pre']
    r1=[tap('n','gnd'),*mos('M1','n',i['W'],i['L'],'p1','ci1','tl'),*mos('M2','n',i['W'],i['L'],'p2','ci2','tl'),*mos('Mt','n',t['W'],t['L'],'tl','clk2','gnd'),
        *mos('M3','n',ln['W'],0.13,'on2','op2','p1'),*mos('M4','n',ln['W'],0.13,'op2','on2','p2'),tap('n','gnd')]
    r2=[tap('p','vdd'),*mos('M5','p',lp['W'],0.13,'on2','op2','vdd'),*mos('M6','p',lp['W'],0.13,'op2','on2','vdd'),*mos('M7','p',pr['W'],0.13,'on2','clk2','vdd'),*mos('M8','p',pr['W'],0.13,'op2','clk2','vdd'),tap('p','vdd')]
    t1n,t1p=tg('T1','c1','ci1','chopb','chop'); t2n,t2p=tg('T2','tn','ci2','chopb','chop')
    t3n,t3p=tg('T3','c1','ci2','chop','chopb'); t4n,t4p=tg('T4','tn','ci1','chop','chopb')
    in_n,in_p=inv('Iv','chop','chopb')
    r3=[tap('n','gnd'),*t1n,*t2n,*t3n,*t4n,*in_n,tap('n','gnd')]
    r4=[tap('p','vdd'),*t1p,*t2p,*t3p,*t4p,*in_p,tap('p','vdd')]
    ntp=12; ltp=(480e3-300)/2956.0/ntp
    r5=[tap('n','gnd'),rhigh_dev('Ra',ntp,round(ltp,2),'vdd','c1'),rhigh_dev('Rb',ntp,round(ltp,2),'vdd','tn'),rhigh_dev('Rn',2,round(PT['rtn_l']/2,2),'tn','c2'),tap('n','gnd')]
    return [r1,r2,r3,r4,r5]
PM=json.load(open('/home/claude/tt26/cmos5l/sim27/ptat_mos.json')); PTM=json.load(open('/home/claude/tt26/cmos5l/sim27/ptat_trip_mos.json'))
def pts_rows():
    r=ptc_rows()[:4]   # comparator + chopper rows (resistor row replaced by the MOS sensor)
    import math
    n=2*math.ceil(PM['rb']/32); ln=PTM['rtn_l']
    m1=mos('Ms1','n',PM['W1'],PM['L'],'c1','c1','gnd')
    m2=[]
    for i in range(PM['K']): m2+=mos(f'Ms2_{i}','n',PM['W1'],PM['L'],'c2','c2','gnd')
    r5=[tap('n','gnd'),*m1,*m2,tap('n','gnd')]
    r6=[tap('n','gnd'),rhigh_dev('R1',n,round(PM['rb']/n,2),'vdd','c1'),rhigh_dev('R2',n,round((PM['rb']-ln)/n,2),'vdd','tn'),rhigh_dev('Rn',2,round(ln/2,2),'tn','c2'),tap('n','gnd')]
    return r[:4]+[r5,r6]
PTS_PORTS={'c1':'down','c2':'down','clk2':'up','chop':'up','op2':'up','vdd':'up','gnd':'up'}
PTC_PORTS={'c1':'down','c2':'down','clk2':'up','chop':'up','op2':'up','vdd':'up','gnd':'up'}
def dsw_rows():
    n,p=tg('Td','dout','inn','refb','ref_en'); n2,p2=tg('Td2','dout','inn','refb','ref_en')
    in_n,in_p=inv('Ir','ref_en','refb')
    return [[tap('n','gnd'),*n,*in_n,tap('n','gnd')],[tap('p','vdd'),*p,*in_p,tap('p','vdd')]]
DSW_PORTS={'dout':'down','inn':'down','ref_en':'up','vdd':'up','gnd':'up'}
if __name__=='__main__':
    for nm,r,p in (('ptc',ptc_rows(),PTC_PORTS),('dsw',dsw_rows(),DSW_PORTS)):
        b=build(nm,r,p); print(nm,round(b['w'],1),round(b['h'],1),sorted(b['spine']))
