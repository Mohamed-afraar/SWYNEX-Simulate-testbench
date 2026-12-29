# LinkedIn post draft — SWYNEX Task 3

Attach the testbench code image, simulation results image, waveform image,
and simulation terminal image. Mention the official @SWYNEX Technologies
page when posting.

---

🧪 Task 3 Completed — SWYNEX VLSI Design Internship

I'm happy to share that I have completed Task 3: "Simulate testbench" as part of my VLSI Design Internship at @SWYNEX Technologies.

In Task 2, I wrote the Verilog RTL for a simulated digital controller. In this task, I simulated it with a self-checking testbench using Icarus Verilog and compared expected vs observed outputs for every case.

What I simulated:
✅ All 16 input combinations of reset, enable, input_a and input_b
✅ Output = 1 only for case T08 (reset OFF, enable ON, both inputs 1)
✅ Registered timing: normal input, reset priority, output on again
✅ Enable-low clear and input-low scenarios
✅ VCD waveform dump and rendered timing waveform
✅ Validation for missing input and non-binary input handling

Simulation result: 21/21 checks passed — 16 combinational + 5 registered timing checks, with ALL TESTS PASSED.

This task taught me that writing RTL is only half the work. A self-checking testbench that compares expected and observed outputs is what gives confidence that the design actually behaves as specified, including reset and enable priority at clock edges.

GitHub repository: https://github.com/Mohamed-afraar/SWYNEX-Simulate-testbench

#SWYNEX #Internship #VLSI #Verilog #DigitalDesign #Electronics
