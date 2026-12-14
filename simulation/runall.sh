#!/bin/bash
# VDPWR = 1.2 V chain (order matters: sizing JSONs -> bias resistors -> sims). Paths are those of the original workspace.
cd /home/claude/tt26/cmos5l/sim27
for s in gmid.py biasR2.py sweep_ota.py noise4.py mc_ota.py cryo.py integ_tran.py integ_tran_mom.py "cmp_run.py mc" dac_sim.py ptat_mos.py ptat_mos2.py ptat_trip12.py ptc_sim2.py dsw_sim.py ota_range.py cold_checks.py; do
  echo "=== $s $(date +%T)"; timeout 3000 python3 $s 2>&1 | tail -4 | cut -c1-300
done
