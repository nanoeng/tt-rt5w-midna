gds read cur_nofill.gds
load tt_um_midna_cryo_ihp
select top cell
drc style drc(full)
# hierarchical per-cell
set cells [cellname list allcells]
set f [open hier_percell.txt w]
foreach c $cells {
  if {$c eq "(UNNAMED)"} continue
  load $c
  drc catchup
  set tot [drc listall count]
  puts $f "CELL $c TOTAL [llength $tot] :: $tot"
  foreach {why boxes} [drc listall why] { puts $f "  $why :: [llength $boxes]" }
}
close $f
# flat
load tt_um_midna_cryo_ihp
flatten tt_um_midna_cryo_flat
load tt_um_midna_cryo_flat
select top cell
drc catchup
set f2 [open flat.txt w]
puts $f2 "FLAT_TOTAL [drc listall count]"
foreach {why boxes} [drc listall why] { puts $f2 "$why :: [llength $boxes]" }
close $f2
quit -noprompt
