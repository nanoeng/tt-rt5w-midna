#!/bin/bash
# generate -> strip markers -> schematic -> DRC / LVS
export PATH=/home/claude/klshim:$PATH
cd /home/claude/tt26/cmos5l/layout6 && python3 tile5.py > tile5.log 2>&1 || exit 1
cd /home/claude/tt26/cmos5l/verify6
python3 -I ../layout6/nofill.py ../layout6/tt_um_midna_cryo_ihp.gds final_tt.gds
python3 ../layout6/strip.py ../layout6/tt_um_midna_cryo_ihp.gds final_ref.gds 51/0
python3 make_sch5.py && python3 conv_sch5.py
