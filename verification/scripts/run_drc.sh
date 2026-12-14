#!/bin/bash
export PATH=/home/claude/klshim:$PATH
export PDK_ROOT=/home/claude/ihp-pdk-dev PDK=ihp-sg13cmos5l
cd /home/claude/tt26/cmos5l/verify
timeout 3000 python3 $PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py --path=${GDS:-cur.gds} --topcell=tt_um_midna_cryo_ihp --run_dir=${RUN:-drc_run} --mp=2 > ${RUN:-drc_run}.log 2>&1
echo done >> ${RUN:-drc_run}.log
