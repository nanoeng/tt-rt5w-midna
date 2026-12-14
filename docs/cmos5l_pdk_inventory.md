# Step 1 - SG13CMOS5L data inventory (read from files, nothing assumed)

Source: IHP-GmbH/IHP-Open-PDK branch `dev` (ihp-sg13cmos5l), README status: "SG13CMOS5L ... preview only".
TT data: TinyTapeout/tt-support-tools tech/ihp-sg13cmos5l, precheck/tech_data.py, tech.py; ttihp-analog-template 82b5123.

## Process facts (README, tech_data.py, tech.py)
- CMOS-only, no SiGe npn HBT; 2 gate oxides (thin 1.2 V logic, thick 3.3 V).
- Metals: Metal1-4 + TopMetal1 (5 metals). No Metal5, TopMetal2, MIM, nBuLay (forbidden layer).
- TopMetal1 reserved by TT for chip power grid (not allowed in projects).
- TT analog pin layer: Metal4 (50/0) with Via3 (49/0); pin pitch 24.48 um, 8 pins.
- Devices: LV/HV NMOS/PMOS (+RF), pnpMPA, antenna/diodevdd/diodevss diodes, rsil/rppd/rhigh, nmoscl ESD,
  cap_cmomi, cap_cmomf (Metal1-4), ntap1/ptap1.  MIM cap NOT available.
- cap_cmomi / cap_cmomf: "NOT validated on CMOS5L silicon"; cmomf: no corner/mismatch spread modelled;
  cmomi: coefficients transferred from SG13G2 by layer count.

## Models
- MOS (sg13_lv_/hv_), corner and mismatch libs, resistors: SYMLINKS to ihp-sg13g2 files (PSP103.6, lot EDJ809 wafer 06).
  psp103/r3_cmc/mosvar Verilog-A: symlinks to ihp-sg13g2.  => same MOS model data as SG13G2; must be run from the CMOS5L tree.
- cap_cmomi/cap_cmomf: native cmos5l Verilog-A; OSDI compiled here with openvaf-r (all 6 objects built OK).
- pnpMPA: native cmos5l libs (not used by this design).

## Decks (libs.tech/klayout/tech)
- drc/ihp-sg13cmos5l.drc, rule_decks/sg13cmos5l_maximal.drc, density.drc, antenna.drc (native); layers_def.drc symlinked to g2.
- lvs/sg13cmos5l.lvs + run_lvs.py. Magic tech files ihp-sg13cmos5l-*.tech present.
- TT precheck has an ihp-sg13cmos5l mode (valid-layer list, pin_label rules).

## Impact on current SG13G2 GDS (tt_um_midna_cryo_ihp.gds, 8693 polygons)
246 polygons on layers invalid in CMOS5L:
- Metal5 (67/0) 102 + pin 1, Via4 (66/0) 57  -> router top layer must move to Metal1-4
- TopMetal1 (126/0) 13 + pin 11, TopVia1 (125/0) 24 -> G2 pin/power layer, forbidden in CMOS5L
- MIM (36/0) 1 + Vmim (129/0) 36, cell `cmim` -> feedback cap must become MOM (cap_cmomi/cmomf)
- nBuLay (32/0) 1 in `ntap1` PyCell of the G2 library (CMOS5L ntap1 has none)
