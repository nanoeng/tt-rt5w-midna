from blocks import *
import json
def bb(c): b=c.bbox(); return b.left/1e3,b.bottom/1e3,b.right/1e3,b.top/1e3
def rhigh_dev(name,nseg,lseg,a,b):
    lseg=round(lseg,2)
    c=pc('rhigh',w='0.5u',l=f'{lseg}u',NumberOfSegments=nseg,SegmentSpacing='1.35u')
    x0,y0,x1,y1=bb(c); w=x1-x0; h=y1-y0
    # mirrored in y: terminals (free ends of segments 0 and n-1) at bottom originally y=-0.28 -> after M0 mirror at +0.28 ; shift by -y0'
    tr=pya.Trans(0,True,0,0)
    # mirrored bbox: y in [-y1,-y0]
    ox=sn(-x0)+0.0; oy=sn(y1)
    ta=(0.25-x0, oy+0.28); tb=(0.25+(nseg-1)*1.35-x0, oy+0.28)
    d=cust(name,c,w,h,[(a,ta[0],ta[1],'M1'),(b,tb[0],tb[1],'M1')],ox=ox,oy=oy,trans=tr); d['spice']=('rhigh',a,b,nseg,lseg); return d
def npn_dev(name,Nx,cb,e):
    c=pc('npn13G2',Nx=Nx,Ny=1)
    W=ly.create_cell(f'{name}_w'); W.insert(pya.CellInstArray(c.cell_index(),pya.Trans(0,0)))
    xe=(Nx-1)*1.85  # right edge of emitter array in um (strips)
    x_right=xe+0.97
    box(W,'M1',-1.75,0.95,-0.7,1.31); box(W,'M1',-1.75,-1.32,-0.7,-0.96)
    box(W,'V1',-1.645,1.035,-1.455,1.225); box(W,'V1',-1.645,-1.225,-1.455,-1.035)
    box(W,'M2',-1.70,-1.32,-1.40,1.32)
    x0,y0,x1,y1=bb(W)
    ecx=(xe)/2.0   # emitter bar centre
    d=cust(name,W,x1-x0,y1-y0,[(cb,-1.55-x0,1.32-y0-0.15,'M2'),(e,ecx-x0,0.60-y0,'M2')],ox=-x0,oy=-y0); d['spice']=('npn',cb,e,Nx); return d
def ota_block_rows():
    rows=ota_rows()
    Rs=json.load(open('/home/claude/tt26/cmos5l/sim27/bias_res.json'))
    rows.append([tap('n','gnd'),
      rhigh_dev('Rbn',Rs['Rbn']['n'],Rs['Rbn']['l_seg'],'vdd','vbn'),rhigh_dev('Rbp',Rs['Rbp']['n'],Rs['Rbp']['l_seg'],'vbp','gnd'),
      rhigh_dev('Rcn',Rs['Rcn']['n'],Rs['Rcn']['l_seg'],'vdd','vcn'),rhigh_dev('Rcp',Rs['Rcp']['n'],Rs['Rcp']['l_seg'],'vcp','gnd'),tap('n','gnd')])
    return rows
def ota_rows_full():
    rows=ota_rows()
    # fix: bias replica devices for the stacked cascode bias (Mcn->vcn,sn ; Mrn9 ; Mcp->vcp,sp ; Mrp3)
    return rows
