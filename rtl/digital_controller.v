// SWYNEX VLSI Design Internship - Task 3: Simulate testbench
// Simulated digital controller (synthetic practice case only).
//
// Logic implemented:
//     output_y = (~reset) & enable & input_a & input_b
//
// The output is 1 only when reset is OFF, enable is ON, and both
// inputs are 1. Reset has the highest priority, followed by enable.
//
// This file contains only synthesizable RTL:
//   1. digital_controller_core - combinational logic.
//   2. digital_controller      - registered version for a clocked system.

`timescale 1ns / 1ps
`default_nettype none

module digital_controller_core (
    input  wire reset,
    input  wire enable,
    input  wire input_a,
    input  wire input_b,
    output wire output_y
);
    assign output_y = (~reset) & enable & input_a & input_b;
endmodule

module digital_controller (
    input  wire clk,
    input  wire reset,
    input  wire enable,
    input  wire input_a,
    input  wire input_b,
    output reg  output_y
);
    wire next_output_y;

    digital_controller_core core_inst (
        .reset    (reset),
        .enable   (enable),
        .input_a  (input_a),
        .input_b  (input_b),
        .output_y (next_output_y)
    );

    // Rising-edge triggered. Reset is synchronous and active-high.
    // When enable is 0 at a rising edge, output_y is cleared to 0;
    // it does not hold its previous value.
    always @(posedge clk) begin
        output_y <= next_output_y;
    end
endmodule

`default_nettype wire
