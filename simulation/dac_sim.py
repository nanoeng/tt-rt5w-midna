from ota27 import *
import json
WU=SIZES['M0'][0]  # unit width from PDK gm/ID sizing (M0 carries 10uA at gm/Id=8)
import json as _jj; IUNIT=_jj.load(open('/home/claude/tt26/cmos5l/gmid/sizes_misc.json'))['dac_unit']['ID_uA']*1e-6; L=1.0
import json as _J; _M=_J.load(open('/home/claude/tt26/cmos5l/gmid/sizes_misc.json'))
w_unit=_M['dac_unit']['W']; L=_M['dac_unit']['L']; WSW=_M['dac_sw_msb']['W']
def deck(code,corner='tt',T=27,vdd=1.2,mm=0):
    ls=[f'.lib {P}/models/cornerMOSlv.lib mos_{corner}{"_mismatch" if mm else ""}','.temp %d'%T,'.options itl4=100','Vdd vdd 0 %g'%vdd,
        f'Iref vdd g {IUNIT}',f'XMr g g 0 0 sg13_lv_nmos w={w_unit:.3f}u l={L}u ng=1 mm_ok={mm}','Vo o 0 0.6']
    for i in range(6):
        wi=w_unit*2**i; ng=1
        on=(code>>i)&1
        ls.append(f'Vb{i} s{i} 0 {vdd if on else 0}')
        ls.append(f'XM{i} m{i} g 0 0 sg13_lv_nmos w={w_unit:.3f}u l={L}u ng=1 m={2**i} mm_ok={mm}')
        ls.append(f'XS{i} o s{i} m{i} 0 sg13_lv_nmos w={max(WSW*2**i/32,0.15):.3f}u l=0.13u ng=1 mm_ok={mm}')
    ls+=['.control','op','let io = -i(Vo)','echo IOUT $&io','.endc','.end']
    return '\n'.join(ls)
def iout(code,**kw):
    f='/tmp/dac.cir'; open(f,'w').write(deck(code,**kw))
    env=dict(os.environ,SPICE_LIB_DIR='/home/claude/ngs/inst/share/ngspice')
    s=subprocess.run([NG,'-b',f],capture_output=True,text=True,cwd='/home/claude/tt26/cmos5l/sim27',env=env).stdout
    m=re.search(r'IOUT\s+([-\d.eE+]+)',s); return float(m.group(1)) if m else float('nan')
if __name__=='__main__':
    res={}
    for c,T,v in (('tt',27,1.2),('ss',125,1.08),('ff',-40,1.32)):
        I=np.array([iout(k,corner=c,T=T,vdd=v) for k in range(64)])
        lsb=(I[63]-I[0])/63; inl=(I-I[0]-lsb*np.arange(64))/lsb; dnl=np.diff(I)/lsb-1
        res[f'{c}_{T}_{v}']=dict(lsb_nA=lsb*1e9,inl_max=float(abs(inl).max()),dnl_max=float(abs(dnl).max()),I63_uA=I[63]*1e6)
        print(c,T,v,res[f'{c}_{T}_{v}'])
    # MC at 4 codes (worst: major carry 31->32)
    dn=[]
    for seed in range(1,41):
        def mi(code):
            d=deck(code,mm=1); d=d.replace('.control','.control\nset rndseed=%d'%seed)
            open('/tmp/dac.cir','w').write(d)
            env=dict(os.environ,SPICE_LIB_DIR='/home/claude/ngs/inst/share/ngspice')
            s=subprocess.run([NG,'-b','/tmp/dac.cir'],capture_output=True,text=True,cwd='/home/claude/tt26/cmos5l/sim27',env=env).stdout
            return float(re.search(r'IOUT\s+([-\d.eE+]+)',s).group(1))
        a,b,c0=mi(31),mi(32),mi(0); dn.append((b-a)/((mi(63)-c0)/63)-1) if False else dn.append((b-a)/(1e-6*0+ (b-c0)/32)-1)
    dn=np.array(dn); res['mc_major_carry_dnl_lsb']=dict(sigma=float(dn.std(ddof=1)),n=len(dn)); print(res['mc_major_carry_dnl_lsb'])
    json.dump(res,open('dac_results.json','w'))
