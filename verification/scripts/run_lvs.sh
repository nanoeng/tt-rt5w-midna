#!/bin/bash
export PATH=/home/claude/klshim:$PATH LC_ALL=C.UTF-8 LANG=C.UTF-8 PYTHONUTF8=1
cd /home/claude/tt26/verify4; GDSX=${GDS:-/home/claude/tt26/layout4/tt_um_midna_cryo_ihp.gds}
python3 -I - <<PY
import klayout.db as db
ly=db.Layout(); ly.read('$GDSX')
top=ly.cell('tt_um_midna_cryo_ihp')
for c in ly.each_cell():
    if c.cell_index()==top.cell_index(): continue
    for li in ly.layer_indexes():
        for s in list(c.shapes(li).each(db.Shapes.STexts)): c.shapes(li).erase(s)
ly.write('/home/claude/tt26/layout4/tt_um_midna_cryo_ihp_lvs.gds')
PY
rm -rf lvs_wi; python3 /home/claude/tt26/pdk/ihp/ihp-sg13g2/libs.tech/klayout/tech/lvs/run_lvs.py --layout=/home/claude/tt26/layout4/tt_um_midna_cryo_ihp_lvs.gds --netlist=sch_prim3.spice --topcell=tt_um_midna_cryo_ihp --run_dir=lvs_wi > lvs_wi.log 2>&1
grep -E "Status|Outcome" lvs_wi.log; python3 -I lvs_diff.py lvs_wi | head -20
