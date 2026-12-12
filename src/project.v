/*
 * Copyright (c) 2026 nanoeng
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

// Interface stub for the hand-drawn analog layout (gds/tt_um_midna_cryo_ihp.gds).
// The behaviour is analog; this file only declares the ports for the flow.
module tt_um_midna_cryo_ihp (
    input  wire       VGND,
    input  wire       VDPWR,    // 1.8v power supply
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    inout  wire [7:0] ua,       // Analog pins, only ua[5:0] can be used
    input  wire       ena,      // always 1 when the design is powered
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

endmodule
