#!/bin/bash
B=/home/claude/klbuild_qt_obj
export LD_LIBRARY_PATH=$B:$B/db_plugins:$B/lay_plugins:/opt/rbenv/versions/3.3.6/lib
export PDK_ROOT=/home/claude/ihp-pdk-dev PDK=ihp-sg13cmos5l QT_QPA_PLATFORM=offscreen LC_ALL=C.UTF-8
export KLAYOUT_PATH=$B:$PDK_ROOT/$PDK/libs.tech/klayout
cd /home/claude/tt26/cmos5l/fill6
timeout 3000 $B/klayout -n sg13cmos5l -zz -r filler.rb -rd output_file=filled.gds in.gds > fill.log 2>&1
echo done >> fill.log
