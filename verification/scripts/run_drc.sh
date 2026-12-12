#!/bin/bash
export PATH=/home/claude/klshim:$PATH LC_ALL=C.UTF-8 LANG=C.UTF-8 PYTHONUTF8=1
cd /home/claude/tt26/verify4 && rm -rf drc_run && mkdir drc_run
timeout 1500 python3 /home/claude/tt26/pdk/ihp/ihp-sg13g2/libs.tech/klayout/tech/drc/run_drc.py --path=${GDS:-/home/claude/tt26/layout4/tt_um_midna_cryo_ihp.gds} --topcell=tt_um_midna_cryo_ihp --run_dir=drc_run --mp=2 > drc_run.log 2>&1
python3 lyrdb_sum.py drc_run | grep -v "Offgrid.*0$" | head -${1:-40}
