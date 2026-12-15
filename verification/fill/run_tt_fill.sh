#!/bin/bash
# Mirrors tinytapeout-ihp-27a/fill/Makefile on ONE tile: (simplify is a no-op for analog cells carrying a 'ua[0]' label)
# step-fill1 Activ+GatPoly (no_metal no_topmetal), step-fill2 Metal1-4 (no_activ no_topmetal), M2 boost, combine.
# A temporary 39/0 ring is added because the filler only fills EdgeSeal holes (TT's wrapper has the real seal ring).
IN=${1:-../verify6/final_tt.gds}; OUT=${2:-../verify6/filled_ref.gds}
B=/home/claude/klbuild_qt_obj
export LD_LIBRARY_PATH=$B:$B/db_plugins:$B/lay_plugins:/opt/rbenv/versions/3.3.6/lib
export PDK_ROOT=/home/claude/ihp-pdk-dev PDK=ihp-sg13cmos5l QT_QPA_PLATFORM=offscreen LC_ALL=C.UTF-8
export KLAYOUT_PATH=$B:$PDK_ROOT/$PDK/libs.tech/klayout
K="$B/klayout -b -zz"; F=$PDK_ROOT/$PDK/libs.tech/klayout/tech/scripts/filler.py
cd /home/claude/tt26/cmos5l/fill_tt && mkdir -p tmp
PATH=/home/claude/klshim:$PATH python3 -I - "$IN" <<'P'
import sys,klayout.db as db
ly=db.Layout(); ly.read(sys.argv[1]); top=ly.top_cell(); li=ly.layer(39,0)
top.shapes(li).insert(db.Region(db.Box(-5000,-5000,207080,318740))-db.Region(db.Box(0,0,202080,313740))); o=db.SaveLayoutOptions(); o.format='GDS2'; o.write_context_info=False; ly.write('tmp/src.gds',o)
P
$K -r ./filler_tt.rb -rd output_file=tmp/f1.gds -rd no_metal=true -rd no_topmetal=true tmp/src.gds > tmp/f1.log 2>&1
$K -r ./filler_tt.rb -rd output_file=tmp/f2.gds -rd no_activ=true -rd no_topmetal=true tmp/src.gds > tmp/f2.log 2>&1
$K -r ./ihp_fill_m2_boost_local.lym -rd output_file=tmp/f2b.gds tmp/f2.gds > tmp/f2b.log 2>&1
python3 ./ihp_fill_combine.py tmp/f2b.gds tmp/f1.gds tmp/comb.gds >> tmp/comb.log 2>&1
PATH=/home/claude/klshim:$PATH python3 -I - "$OUT" <<'P'
import sys,klayout.db as db
ly=db.Layout(); ly.read('tmp/comb.gds'); l=ly.find_layer(39,0); n=0
for c in ly.each_cell():
    if l is not None: n+=c.shapes(l).size(); c.shapes(l).clear()
o=db.SaveLayoutOptions(); o.format='GDS2'; o.write_context_info=False; ly.write(sys.argv[1]); print('ring removed',n)
P
