<!---
This file is used to generate your project datasheet.
-->

## How it works

A weak-inversion charge integrator (folded-cascode OTA, Cf = 100 fF) with a 6-bit current DAC,
a StrongARM comparator, a PTAT delta-VGS temperature sensor with a chopped comparator and a
dual-slope reference switch. All blocks share the tile supply. There is no on-chip ADC:
digitisation is done off-chip with the comparator bit and the DAC.

Analog pins: ua[0] integrator input (virtual ground), ua[1] VREF, ua[2] integrator output,
ua[3]/ua[5] PTAT delta-VGS nodes, ua[4] DAC output current. Digital: ui[0..5] DAC code,
ui[6] integrator reset, ui[7] comparator clock, uo[0] comparator output, uo[1] PTAT comparator
output, uio[0] chop phase, uio[1] reference enable, uio[2] PTAT comparator clock.

Status: **pre-silicon**. All performance numbers are simulations with the IHP SG13CMOS5L tree
(PSP103 MOS model files shared with SG13G2; not measurements). Cf is a metal-oxide-metal capacitor
(cap_cmomi, 100.153 fF), which IHP lists as not yet validated on CMOS5L silicon. See `verification/results/`
for DRC/LVS/Magic outputs; global density rules are open on the unfilled GDS (the tile is submitted unfilled).

## How to test

Apply 1.2 V (VDPWR, as given by Tiny Tapeout staff; all simulations use 1.2 V, corners 1.08-1.32 V, mid-supply 0.6 V). Keep ua[1] (VREF) and the integrator input near 0.6 V. Pulse ui[6] to reset the integrator, inject charge at ua[0], clock ui[7]
and read uo[0]; step the DAC with ui[0..5] and measure its current at ua[4]. Measure ua[3]/ua[5]
for the delta-VGS sensor. Analog pin path limits quoted on the Tiny Tapeout analog page are for
sky130 (< 500 ohm, < 5 pF, 4 mA); the values for the IHP shuttles were not confirmed.

## External hardware

Source-measure unit or precision DMM (DAC current, VREF), low-capacitance scope or low-noise
preamp for ua[2], waveform generator for charge injection, FPGA or microcontroller for timing.
