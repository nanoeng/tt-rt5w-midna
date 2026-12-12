#!/bin/bash
B=/home/claude/klbuild_qt_obj
export LD_LIBRARY_PATH=$B:$B/db_plugins:$B/lay_plugins:/opt/rbenv/versions/3.3.6/lib
export KLAYOUT_PATH=$B:/home/claude/tt26/pdk/ihp/ihp-sg13g2/libs.tech/klayout
export PDK_ROOT=/home/claude/tt26/pdk/ihp PDK=ihp-sg13g2 QT_QPA_PLATFORM=offscreen LC_ALL=C.UTF-8
cd /home/claude/tt26/fillq
timeout 3000 $B/klayout -n sg13g2 -zz -r /home/claude/tt26/fillq/filler.rb -rd output_file=filled_q.gds in.gds > fillq.log 2>&1
echo done >> fillq.log
