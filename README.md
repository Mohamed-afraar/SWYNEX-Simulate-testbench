# SWYNEX Task 3 — Simulate testbench

**Internship:** SWYNEX VLSI Design Internship  
**Task:** Task 3 — Simulate testbench  
**Project:** Simulated digital controller  
**Author:** Mohamed Afraar J

## Objective

Simulate the digital controller testbench, compare expected and observed
outputs, and produce reproducible validation evidence: a simulation log, a
results table, a VCD waveform dump, and a rendered waveform image.

This task builds on Task 1 (logic specification) and Task 2 (Verilog RTL).
Only the supplied synthetic practice data is used.

## Logic under test

```verilog
output_y = (~reset) & enable & input_a & input_b;
```

In simple words, the output is `1` only when:

- `reset = 0` — reset is OFF
- `enable = 1` — enable is ON
- `input_a = 1`
- `input_b = 1`

In every other combination, the output is `0`. Reset has the highest
priority, followed by enable. Of the 16 supplied input combinations, only
case `T08` produces output `1`.

## What the testbench simulates

The self-checking testbench in
[`tb/tb_digital_controller.v`](tb/tb_digital_controller.v) runs two phases:

### 1. Exhaustive combinational simulation (T01–T16)

All 16 combinations of `reset`, `enable`, `input_a`, and `input_b` are
applied to `digital_controller_core` in the same order as the supplied
`data/practice-data.csv`. For each case the testbench computes the expected
output from the specified logic and compares it with the observed output.

### 2. Registered timing simulation (R01–R05)

The registered `digital_controller` is simulated with a 10 ns clock
(rising edges at 5 ns, 15 ns, 25 ns, …). Inputs change on falling edges so
they are stable before the next rising edge samples them:

| Case | Scenario | Inputs at rising edge | Expected registered output |
|---|---|---|---|
| R01 | Normal input | reset=0, enable=1, a=1, b=1 | 1 |
| R02 | Reset priority | reset=1, enable=1, a=1, b=1 | 0 |
| R03 | Output on again | reset=0, enable=1, a=1, b=1 | 1 |
| R04 | Enable low clears | reset=0, enable=0, a=1, b=1 | 0 |
| R05 | Input low | reset=0, enable=1, a=0, b=1 | 0 |

## Simulation result

The simulation was run with **Icarus Verilog 12.0**:

```text
CHECKS: 21 PASS: 21 FAIL: 0
ALL TESTS PASSED
```

- Combinational: **16/16 passed**; output `1` only for case `T08`.
- Registered: **5/5 passed**; registered outputs after successive rising
  edges were **1, 0, 1, 0, 0**.
- Validation script: **ALL VALIDATION CASES PASSED**.

Evidence files:

- [`results/simulation_log.txt`](results/simulation_log.txt) — full
  simulator output with PASS/FAIL per case.
- [`results/simulation_results.csv`](results/simulation_results.csv) —
  expected vs observed output for all 21 checks, written by the testbench.
- [`results/validation.csv`](results/validation.csv) — validation cases
  with expected result, observed result, and evidence.
- [`results/digital_controller.vcd`](results/digital_controller.vcd) — VCD
  waveform dump from the simulation.
- [`results/waveform.svg`](results/waveform.svg) — rendered registered
  waveform (also available as `results/waveform.png`).

## Validation cases

| Test | Case | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Normal input (practice T08) | output=1 | output=1 | PASS |
| T02 | Missing/empty input (synthetic) | flagged, not replaced | missing/empty input_a flagged | PASS |
| T03 | Constraint violation: reset=1, enable=1, a=1, b=1 | output=0 | core=0, registered=0 | PASS |
| T04 | Exhaustive combinational simulation | 16/16 match, 1 only for T08 | 16/16 passed | PASS |
| T05 | Registered timing scenarios | outputs 1,0,1,0,0 | outputs 1,0,1,0,0 | PASS |
| T06 | Non-binary input (synthetic, input_a=2) | flagged, not replaced | non-binary input_a flagged | PASS |

Missing or non-binary values are treated as errors and flagged by
`scripts/validate_simulation.py`; they are never silently replaced with a
default value.

## How to reproduce

Requirements: Icarus Verilog (`iverilog`, `vvp`), Python 3, and
`matplotlib` + `Pillow` for the waveform/evidence images.

```bash
make validate   # compile + simulate + validate evidence
make waveform   # simulate + render waveform.png / waveform.svg from the VCD
make sim        # compile + simulate only
```

Equivalent manual commands:

```bash
iverilog -g2012 -o results/tb_digital_controller.vvp \
    rtl/digital_controller.v tb/tb_digital_controller.v
vvp results/tb_digital_controller.vvp
python3 scripts/validate_simulation.py
python3 scripts/make_waveform.py
```

## Original-to-output workflow

1. Started from the Task 2 RTL (`rtl/digital_controller.v`) and the
   supplied synthetic `data/practice-data.csv` (16 cases) with
   `data/data-dictionary.csv`.
2. Wrote a self-checking testbench that applies every practice case,
   computes expected outputs from the specified logic, compares them with
   observed outputs, and records PASS/FAIL.
3. Added five registered timing scenarios to verify clock-edge behaviour:
   normal operation, reset priority, recovery, enable-low clear, and
   input-low.
4. Ran the simulation with Icarus Verilog, producing the log, results CSV,
   and VCD waveform dump.
5. Validated the evidence with a Python checker, including synthetic
   missing-input and non-binary-input cases.
6. Rendered the waveform image from the VCD dump for visual inspection.

## Assumptions and decisions

- Single clock, **rising-edge triggered**, 10 ns period in simulation.
- Reset is **synchronous** and **active-high** in the registered module.
- Enable is **active-high**; when `enable = 0` at a rising edge, the
  registered output is **cleared to 0** (it does not hold), matching the
  supplied data.
- Registered latency is **one clock cycle**.
- Testbench inputs change on falling edges, so setup/hold around rising
  edges is clean by construction.
- Expected outputs come from the Task 1 specification, not from the RTL,
  so the comparison is independent.

## Limitations

- This is zero-delay RTL simulation: no gate delays, timing arcs, or
  setup/hold violations are modelled.
- No synthesis, place-and-route, power, or clock-domain-crossing analysis
  is included; those are outside this simulated task.
- The practice data is synthetic and small (16 cases), so results prove
  the specified logic, not a real-world controller requirement.
- Missing/non-binary handling is validated at the data-checking level;
  the Verilog testbench itself drives only binary stimulus.

## Repository structure

```text
SWYNEX-Simulate-testbench/
├── README.md
├── Makefile
├── rtl/
│   └── digital_controller.v
├── tb/
│   └── tb_digital_controller.v
├── data/
│   ├── practice-data.csv
│   └── data-dictionary.csv
├── scripts/
│   ├── validate_simulation.py
│   ├── make_waveform.py
│   └── make_evidence_images.py
├── results/
│   ├── simulation_log.txt
│   ├── simulation_results.csv
│   ├── validation.csv
│   ├── digital_controller.vcd
│   ├── waveform.svg
│   └── waveform.png
└── docs/
    └── linkedin_post.md
```
