# VDPWR = 1.2 V update (14 Dec 2026)

Tiny Tapeout staff: the IHP shuttle supply (VDPWR) is **1.2 V**. All earlier numbers (sizing, simulation, STL, layout) used 1.8 V with
`sg13_lv_*` thin-oxide devices, whose model header lists max VDS 1.5 V / VGS 1.6 V (cornerMOSlv.lib), so 1.8 V was outside the device rating.
Everything was redone at 1.2 V: PVT corners are now 1.08 / 1.2 / 1.32 V (+-10 %), mid-supply / input common mode 0.6 V.

## What was re-done
1. gm/ID tables (`sizing/lut_c5l_12V.json`; |VDS| grid 0.15/0.3/0.6/0.85 V, VGS to 0.95 V, PMOS source at 1.2 V).
2. OTA search (`sizing/sizer_12.py`): same specs (GBW 10 MHz, CL 1 pF, A0 >= 56 dB, noise factor <= 6, fT >= 3 GBW, gm/ID >= 20 everywhere = weak inversion),
   new VDS budget per branch (source 0.15, cascodes 0.3, mirror 0.15, input 0.85 V). Same branch current (ID1 = 2.244 uA).
3. Switch / misc sizing (`sizing/sizer2_12.py`, `sw_lut_12.py`): switches that sit at mid-supply are sized from Ron at |VGS| = 0.6 V (not 1.8 V as before).
4. Full simulation chain (`simulation/`), RTAMT + Psy-TaLiRo (`stl/`), layout regenerated, official checks re-run.

## Sizing changes (W/L, um)
| Device | 1.8 V | 1.2 V |
|---|---|---|
| M1/M2 input | 30.7/2.0 | 31.08/2.0 |
| M3/M4 PMOS source | 12.85/0.5 | 29.23/0.5 |
| M5/M6 PMOS cascode | 5.47/0.5 | 13.07/0.5 |
| M7/M8 NMOS cascode | 1.81/0.5 | 7.15/1.0 |
| M9/M10 mirror | 3.26/1.0 | 6.27/2.0 |
| M0 tail | 6.52/1.0 | 12.25/2.0 |
| TG n / p (chopper, ref switch) | 0.446 / 1.397 | 5.871 / 11.165 |
| reset switch (n) | 0.30 | 3.914 |
| DAC MSB switch | 2.788 | 4.246 |
| comparator input / latch n / latch p | 11.49 / 4.85 / 8.31 | 12.77 / 5.19 / 9.44 |
| PTAT unit W (L = 1) / bias R | 6.04 / 264.5 um | 6.38 / 163.6 um |

## Simulation results (ngspice + PSP103 OSDI, IHP SG13CMOS5L tree)
| Item | 1.8 V | 1.2 V |
|---|---|---|
| OTA nominal (tt, 27 C): A0 / GBW / PM / P | 61.9 dB / 11.7 MHz / 81.3 deg / 40.3 uW | 58.8 dB / 9.79 MHz / 77.0 deg / 26.9 uW |
| OTA over 45 corners (5 MOS x -40/27/125 C x VDD +-10 %) A0 | 57.7 .. 65.4 dB | 54.3 .. 62.0 dB |
| ... PM | 80.2 .. 82.7 deg | 74.0 .. 79.8 deg |
| ... GBW | 7.9 .. 17.9 MHz | 6.76 .. 14.8 MHz |
| ... power | 20.1 .. 85.7 uW | 12.2 .. 61.2 uW |
| OTA at 84 K (extrapolated model): A0 / PM / P | 66.3 dB / 65.3 deg / 27.4 uW | 58.5 dB / 66.2 deg / 16.8 uW |
| Input-referred noise 27 C: 1 kHz / 100 kHz / total | 497 / 59 nV/rtHz / 123 uV | 456 / 60 nV/rtHz / 143 uV |
| OTA input offset MC (200 draws), sigma | 2.05 mV | 1.78 mV |
| Integrator gain error, ideal Cf, 7 corners | -0.68 .. +1.90 % | -1.12 .. -0.48 % |
| Integrator gain error, cap_cmomi Cf, 7 corners | -0.73 .. +1.85 % | -1.16 .. -0.52 % |
| Integrator at 84 K (extrapolated): tt / ss 1.08 V / ff 1.32 V | not run | -0.93 / -2.47 / -0.59 % |
| Comparator offset over 45 PVT corners | n/a (4 non-converged) | 0.11 .. 5.4 mV (2 corners need Gear integration) |
| Comparator offset MC (93 of 100 converged), sigma | 4.2 mV | 3.51 mV |
| DAC LSB / INL / DNL (tt) | 692 nA / 0.014 / 0.020 LSB | 597 nA / 0.071 / 0.129 LSB |
| DAC worst corner (ss 125 C, 1.08 V) INL / DNL | 0.044 / 0.075 LSB | 0.156 / 0.312 LSB |
| DAC major-carry DNL MC sigma (40 draws) | 3.26 LSB | 3.59 LSB |
| PTAT chopped comparator flips at | -171 C | -171 C (tap resistor 5.43 um, re-tuned) |
| PTAT trip over +-10 % VDD (tt) | -191 .. -151 C | -193 .. -150 C |
| RTAMT + Psy-TaLiRo min robustness R1 A0>=40 dB / R2 PM>=60 / R3 GBW>=5 MHz / R4 P<=100 uW / R5 gain err<=2 % | 18.6 / 20.2 / 3.85 / 34.9 / 0.67 | 16.1 / 14.3 / 2.06 / 46.9 / 0.91 |

No STL requirement is falsified (122 unique simulations).

## New 1.2 V-specific findings
- **Mid-supply switches.** A transmission gate between nodes at 0.6 V has only 0.6 V of gate drive. Sized for Ron = 1 kOhm per device at 27 C it needs W = 5.9 um (n) / 11.2 um (p), about 13x wider than at 1.8 V. At 84 K (model extrapolated below -40 C) the same switch measures 7.1 kOhm at 0.6 V (2.3 kOhm for the 1.8 V design). The DAC current source tolerates it (DAC current error below the 0.0005 LSB print resolution with the output node at 0.84 V, the full-scale case), and the 84 K integrator run resets the output to 0.5997 V inside the 200 ns reset pulse. The switch is therefore the circuit most affected by the lower supply.
- **Signal range.** OTA unity-gain linear range (error <= 10 mV): 0.15 .. 1.01 V (tt, 27 C), 0.33 .. 0.94 V (ss, 84 K, 1.08 V). With VCM = 0.6 V the usable integrator swing is about 0.27 V below and 0.34 V above VCM in the worst corner; the 100 mV test step used here fits.
- **Supply sensitivity of the PTAT trip** is unchanged in kind: about 21 K per 0.12 V.
- **Absolute-maximum check.** Highest simulated supply is 1.32 V, below the model limits (VDS 1.5 V, VGS 1.6 V).

## Layout changes
- The wider devices make the OTA 135 x 65.9 um (was 97.7 x 64.0), so OTA + comparator + DAC no longer fit in one row of the 202.08 um tile.
  New floorplan: OTA (14, 40), DAC (157, 40), comparator (90, 114.9), PTAT (14, 170.3), dual-slope switch (16, 262.8); Cf unchanged.
- Official checks on the regenerated GDS (HeatTrans dropped, NoMetFiller written as Metal1-4 nofill; see README): KLayout DRC 0 geometric errors (same 7 global density items); filled reference M3.j 31.6 %, M4.j 33.1 % still below 35 %;
  Magic flat tile 0, per-cell 25 hits in 22 transistor PyCells (LU.b 16, LU.a 6, M1.d 2, Gat.e 1); KLayout LVS PASS (65 MOS, 7 rhigh, cap_cmomi); TT precheck passed.
- Long Metal4 verticals now carry the comparator inputs (ua[1], ua[2]) from y = 115 um down to the bottom channel; coupling to the digital lanes was not extracted or simulated.

## Limits
Same caveats as before: models are the SG13G2 PSP103 fits shared by the CMOS5L tree, cap_cmomi is not validated on CMOS5L silicon, no antenna check, no parasitic extraction, temperatures below -40 C are model extrapolation.
The 1.2 V figure comes from Tiny Tapeout staff; it is not stated in the files read. Digital-pin logic levels were not checked.
