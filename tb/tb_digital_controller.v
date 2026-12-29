// Self-checking testbench for SWYNEX Task 3: Simulate testbench.
//
// The testbench simulates the digital controller from Task 2 and compares
// observed outputs against expected outputs. It checks:
//   1. All 16 combinational input combinations (practice cases T01-T16).
//   2. Five registered timing scenarios: normal input, reset priority,
//      output on again, enable-low clear, and input-low.
//
// Results are printed to the simulation log, written to
// results/simulation_results.csv, and dumped as a VCD waveform to
// results/digital_controller.vcd.

`timescale 1ns / 1ps
`default_nettype none

module tb_digital_controller;
    reg clk;
    reg reset;
    reg enable;
    reg input_a;
    reg input_b;
    wire core_output_y;
    wire registered_output_y;

    integer i;
    integer checks;
    integer errors;
    integer csv_file;
    reg expected;

    digital_controller_core core_dut (
        .reset    (reset),
        .enable   (enable),
        .input_a  (input_a),
        .input_b  (input_b),
        .output_y (core_output_y)
    );

    digital_controller registered_dut (
        .clk      (clk),
        .reset    (reset),
        .enable   (enable),
        .input_a  (input_a),
        .input_b  (input_b),
        .output_y (registered_output_y)
    );

    // 10 ns clock period: rising edges at 5 ns, 15 ns, 25 ns, ...
    initial begin
        clk = 1'b0;
        forever #5 clk = ~clk;
    end

    task check_registered;
        input [31:0] test_number;
        input expected_value;
        input [255:0] case_name;
        begin
            @(posedge clk);
            #1;
            checks = checks + 1;
            if (registered_output_y !== expected_value) begin
                errors = errors + 1;
                $display("FAIL R%02d %0s expected=%b observed=%b",
                         test_number, case_name, expected_value,
                         registered_output_y);
                $fdisplay(csv_file, "R%02d,registered,%b,%b,%b,%b,%b,%b,FAIL",
                          test_number, reset, enable, input_a, input_b,
                          expected_value, registered_output_y);
            end else begin
                $display("PASS R%02d %0s expected=%b observed=%b",
                         test_number, case_name, expected_value,
                         registered_output_y);
                $fdisplay(csv_file, "R%02d,registered,%b,%b,%b,%b,%b,%b,PASS",
                          test_number, reset, enable, input_a, input_b,
                          expected_value, registered_output_y);
            end
        end
    endtask

    initial begin
        $dumpfile("results/digital_controller.vcd");
        $dumpvars(0, tb_digital_controller);

        csv_file = $fopen("results/simulation_results.csv", "w");
        if (csv_file == 0) begin
            $display("FAIL could not open results/simulation_results.csv");
            $fatal(1);
        end
        $fdisplay(csv_file,
                  "test_id,phase,reset,enable,input_a,input_b,expected_output,observed_output,result");

        checks = 0;
        errors = 0;
        reset = 1'b1;
        enable = 1'b0;
        input_a = 1'b0;
        input_b = 1'b0;

        $display("SWYNEX Task 3 - Simulate testbench");
        $display("DUT: digital_controller_core + digital_controller");
        $display("Logic: output_y = (~reset) & enable & input_a & input_b");

        // Exhaustive combinational simulation. The loop order matches the
        // supplied practice-data.csv order, so i + 1 is the T-case number.
        for (i = 0; i < 16; i = i + 1) begin
            {reset, enable, input_a, input_b} = i[3:0];
            #1;
            expected = (~reset) & enable & input_a & input_b;
            checks = checks + 1;
            if (core_output_y !== expected) begin
                errors = errors + 1;
                $display("FAIL T%02d core reset=%b enable=%b a=%b b=%b expected=%b observed=%b",
                         i + 1, reset, enable, input_a, input_b,
                         expected, core_output_y);
                $fdisplay(csv_file, "T%02d,combinational,%b,%b,%b,%b,%b,%b,FAIL",
                          i + 1, reset, enable, input_a, input_b,
                          expected, core_output_y);
            end else begin
                $display("PASS T%02d core reset=%b enable=%b a=%b b=%b expected=%b observed=%b",
                         i + 1, reset, enable, input_a, input_b,
                         expected, core_output_y);
                $fdisplay(csv_file, "T%02d,combinational,%b,%b,%b,%b,%b,%b,PASS",
                          i + 1, reset, enable, input_a, input_b,
                          expected, core_output_y);
            end
        end

        // Registered timing simulation. Inputs change on the falling edge
        // so they are stable before the next rising edge samples them.
        @(negedge clk);
        reset = 1'b0; enable = 1'b1; input_a = 1'b1; input_b = 1'b1;
        check_registered(1, 1'b1, "registered normal input");

        @(negedge clk);
        reset = 1'b1; enable = 1'b1; input_a = 1'b1; input_b = 1'b1;
        check_registered(2, 1'b0, "registered reset priority");

        @(negedge clk);
        reset = 1'b0; enable = 1'b1; input_a = 1'b1; input_b = 1'b1;
        check_registered(3, 1'b1, "registered output on again");

        @(negedge clk);
        reset = 1'b0; enable = 1'b0; input_a = 1'b1; input_b = 1'b1;
        check_registered(4, 1'b0, "registered enable low clears");

        @(negedge clk);
        reset = 1'b0; enable = 1'b1; input_a = 1'b0; input_b = 1'b1;
        check_registered(5, 1'b0, "registered input low");

        $fclose(csv_file);
        $display("CHECKS: %0d PASS: %0d FAIL: %0d",
                 checks, checks - errors, errors);

        if (errors == 0) begin
            $display("ALL TESTS PASSED");
        end else begin
            $display("TESTS FAILED: %0d error(s)", errors);
            $fatal(1);
        end
        $finish;
    end
endmodule

`default_nettype wire
