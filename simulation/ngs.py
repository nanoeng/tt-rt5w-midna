import subprocess,os,numpy as np,re
NG='/home/claude/ngs/inst/bin/ngspice'
P='/home/claude/ihp-pdk-dev/ihp-sg13cmos5l/libs.tech/ngspice'
def run(deck, out_vars, tag='x', timeout=600):
    """deck: netlist text incl. analysis cmd in .control (use {out} placeholder file). Returns np array."""
    f=f'/tmp/{tag}.cir'; o=f'/tmp/{tag}.dat'
    if os.path.exists(o): os.remove(o)
    open(f,'w').write(deck.replace('{out}',o))
    env=dict(os.environ,SPICE_LIB_DIR='/home/claude/ngs/inst/share/ngspice')
    r=subprocess.run([NG,'-b',f],capture_output=True,text=True,cwd='/home/claude/tt26/cmos5l/sim27',env=env,timeout=timeout)
    if not os.path.exists(o): raise RuntimeError(r.stdout[-1500:]+r.stderr[-500:])
    return np.loadtxt(o), r.stdout
