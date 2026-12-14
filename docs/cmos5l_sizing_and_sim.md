# Step 2 - gm/ID sizing and simulation on the SG13CMOS5L tree (superseded: these were run at 1.8 V; see vdd_1p2V_update.md for the 1.2 V results)

Run from IHP-Open-PDK `dev`/ihp-sg13cmos5l (PDK_ROOT=ihp-pdk-dev, PDK=ihp-sg13cmos5l), ngspice + OSDI built from its Verilog-A (openvaf-r).

- gm/ID LUTs (36 tables, W=10u ng=4, L 0.13..4, VDS 0.2/0.5/0.9): max relative difference to the previous tables = 0.
  Cause: sg13g2_moslv_{mod,parm,stat,mismatch}.lib and cornerMOSlv/RES libs are symlinks to the SG13G2 files (md5 identical).
- Sizers (sizer_wi, sizer2_wi) rerun on the new tables: sizes_ota.json byte-identical, sizes_misc.json identical except a note string.
- Full sim chain rerun (bias R, OTA corners/noise/MC, integrator, comparator, DAC, switches, PTAT/comparator): all deterministic
  results identical to 0.0; Monte-Carlo files differ only by random draw (DAC DNL sigma 3.271 vs 3.255; OTA offset MC).
- RTAMT + Psy-TaLiRo (125 unique sims): robustness identical, no requirement falsified.
- Two scripts referenced cornerHBT.lib (ptc_sim2 leftover include; cryo.py npn13G2 extrapolation). HBT does not exist in CMOS5L:
  ptc_sim2 fixed (no HBT device in its deck) and reproduces; cryo.py HBT branch is not valid on CMOS5L and is dropped.
- Feedback capacitor: MIM does not exist.  cap_cmomi (feed=double) from the CMOS5L model, AC at 1 MHz:
  10x10 um M1-M4 = 100.15 fF (8x8: 59.8 fF; 5x5: 21.1 fF); M2-M4 10x10 = 75.7 fF.  cap_cmomf M1-M4 10x10 = 128.7 fF.
  Integrator transient with cap_cmomi Cf over 7 PVT corners: gain error -0.73..+1.85 % (ideal-C case: -0.43..+1.90 %).
- Caveats from the PDK itself: cap_cmomi/cmomf "not validated on CMOS5L silicon"; no corner or mismatch spread modelled for them;
  PDK status "preview".  MOS data are the SG13G2 PSP103 fits, not CMOS5L-specific measurements.
