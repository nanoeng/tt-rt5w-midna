#!/bin/bash
# usage: mdrc.sh gds cell outprefix
export PDK_ROOT=/home/claude/tt26/pdk/ihp PDK=ihp-sg13g2 LC_ALL=C.UTF-8 PATH=/home/claude/magicbin/bin:$PATH
cd /home/claude/tt26/verify4
cat > /tmp/d_$3.tcl <<T
gds read $1
load $2
select top cell
drc style drc(full)
drc catchup
puts "DRC_TOTAL: [drc listall count]"
set f [open drc_$3.txt w]
foreach {why boxes} [drc listall why] { puts \$f "\$why :: [llength \$boxes]" }
close \$f
quit -noprompt
T
timeout 3000 magic -dnull -noconsole -T ihp-sg13g2 -rcfile $PDK_ROOT/ihp-sg13g2/libs.tech/magic/ihp-sg13g2.magicrc /tmp/d_$3.tcl > mdrc_$3.log 2>&1
grep DRC_TOTAL mdrc_$3.log; cat drc_$3.txt
