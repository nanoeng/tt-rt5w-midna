#!/bin/bash
export PATH=/home/claude/klshim:$PATH LC_ALL=C.UTF-8 LANG=C.UTF-8 PYTHONUTF8=1 PDK_ROOT=/home/claude/ihp-pdk-dev PDK=ihp-sg13cmos5l
cd /home/claude/tt26/cmos5l/verify; GDSX=${GDS:-final_tt.gds}
python3 -I - <<PY
import klayout.db as db
ly=db.Layout(); ly.read('$GDSX')
top=ly.cell('tt_um_midna_cryo_ihp')
for c in ly.each_cell():
    if c.cell_index()==top.cell_index(): continue
    for li in ly.layer_indexes():
        for s in list(c.shapes(li).each(db.Shapes.STexts)): c.shapes(li).erase(s)
ly.write('lvs_in.gds')
PY
rm -rf ${RUN:-lvs_run}; python3 $PDK_ROOT/$PDK/libs.tech/klayout/tech/lvs/run_lvs.py --layout=lvs_in.gds --netlist=sch_prim3.spice --topcell=tt_um_midna_cryo_ihp --run_dir=${RUN:-lvs_run} > ${RUN:-lvs_run}.log 2>&1
grep -E "Status|Outcome|Errors|Warnings" ${RUN:-lvs_run}.log | head; tail -5 ${RUN:-lvs_run}.log | cut -c1-200
