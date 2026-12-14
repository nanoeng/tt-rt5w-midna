import json
from eng import *
S=json.load(open('/home/claude/tt26/cmos5l/gmid/sizes_ota.json'))['sizes']
M=json.load(open('/home/claude/tt26/cmos5l/gmid/sizes_misc.json'))
def sz(k): return S[k]['W'],S[k]['L']
def D(name,t,key,d,g,s,): w,l=sz(key); return mos(name,t,w,l,d,g,s)
def ota_rows():
    rs=M['reset_sw']
    r1=[tap('n','gnd'),*D('M9','n','M9','m1','a','gnd'),*D('M10','n','M10','m2','a','gnd'),*D('M7','n','M7','a','vcn','m1'),*D('M8','n','M8','out','vcn','m2'),
        *D('Mcn','n','M7','vcn','vcn','sn'),*D('Mrn9','n','M9','sn','sn','gnd'),tap('n','gnd')]
    r2=[tap('n','gnd'),*D('M1','n','M1','x1','inp','tail'),*D('M2','n','M2','x2','inn','tail'),*D('M0','n','M0','tail','vbn','gnd'),*D('Mrn','n','M0','vbn','vbn','gnd'),
        *mos('Msw','n',rs['W'],rs['L'],'out','rst','inn'),tap('n','gnd')]
    r3=[tap('p','vdd'),*D('M3','p','M3','x1','vbp','vdd'),*D('M4','p','M3','x2','vbp','vdd'),*D('M5','p','M5','a','vcp','x1'),*D('M6','p','M5','out','vcp','x2'),
        *D('Mrp','p','M3','vbp','vbp','vdd'),*D('Mcp','p','M5','vcp','vcp','sp'),*D('Mrp3','p','M3','sp','sp','vdd'),tap('p','vdd')]
    return [r1,r2,r3]
OTA_PORTS={'inp':'down','inn':'down','out':'down','vdd':'up','gnd':'up','rst':'up'}
def cmp_rows():
    i=M['cmp_in']; ln=M['cmp_latch_n']; lp=M['cmp_latch_p']; t=M['cmp_tail']; pr=M['cmp_pre']
    r1=[tap('n','gnd'),*mos('M1','n',i['W'],i['L'],'p1','inp','tl'),*mos('M2','n',i['W'],i['L'],'p2','inn','tl'),*mos('Mt','n',t['W'],t['L'],'tl','clk','gnd'),
        *mos('M3','n',ln['W'],0.13,'on','op','p1'),*mos('M4','n',ln['W'],0.13,'op','on','p2'),tap('n','gnd')]
    r2=[tap('p','vdd'),*mos('M5','p',lp['W'],0.13,'on','op','vdd'),*mos('M6','p',lp['W'],0.13,'op','on','vdd'),*mos('M7','p',pr['W'],0.13,'on','clk','vdd'),*mos('M8','p',pr['W'],0.13,'op','clk','vdd'),tap('p','vdd')]
    return [r1,r2]
CMP_PORTS={'inp':'down','inn':'down','clk':'up','op':'up','vdd':'up','gnd':'up'}
def dac_rows(ncol=8):
    u=M['dac_unit']; wsw=M['dac_sw_msb']['W']
    devs=[*mos('Mr','n',u['W'],u['L'],'g','g','gnd')]
    for i in range(6):
        for j in range(2**i): devs+=mos(f'Mu{i}_{j}','n',u['W'],u['L'],f'm{i}','g','gnd')
    sw=[]
    for i in range(6): sw+=mos(f'Ms{i}','n',max(wsw*2**i/32,0.30),0.13,'dout',f's{i}',f'm{i}')
    rows=[]; allv=devs
    for k in range(0,len(allv),ncol): rows.append([tap('n','gnd')]+allv[k:k+ncol]+[tap('n','gnd')])
    rows.append([tap('n','gnd')]+sw+[tap('n','gnd')])
    return rows
DAC_PORTS={'dout':'down','s0':'up','s1':'up','s2':'up','s3':'up','s4':'up','s5':'up','vdd':'up','gnd':'up'}
if __name__=='__main__':
    for nm,rows,ports in (('ota',ota_rows(),OTA_PORTS),('cmp',cmp_rows(),CMP_PORTS),('dac',dac_rows(),DAC_PORTS)):
        b=build(nm,rows,ports); print(nm,round(b['w'],1),round(b['h'],1),len(b['spine']))
