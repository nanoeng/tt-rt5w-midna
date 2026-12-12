gds read cur_nofill.gds
set f [open devrules.txt w]
foreach c [cellname list allcells] {
 if {$c eq "(UNNAMED)"} continue
 load $c
 select top cell
 drc style drc(full)
 drc catchup
 foreach {why boxes} [drc listall why] { puts $f "$c|$why|[llength $boxes]" }
}
close $f
quit -noprompt
