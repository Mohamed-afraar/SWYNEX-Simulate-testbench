#!/usr/bin/env python3
"""Validate SWYNEX Task 3 simulation evidence.

Checks the supplied practice data, the Verilog simulation results CSV, and
the required normal / missing-input / constraint-violation validation cases.
Missing or non-binary values are reported as errors; they are never silently
replaced with a default value.
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRACTICE_DATA = ROOT / "data" / "practice-data.csv"
SIM_RESULTS = ROOT / "results" / "simulation_results.csv"
SIM_LOG = ROOT / "results" / "simulation_log.txt"
VALIDATION_OUT = ROOT / "results" / "validation.csv"

BINARY_FIELDS = ["reset", "enable", "input_a", "input_b", "expected_output"]


def expected_output(row):
    return int(
        (not int(row["reset"]))
        and int(row["enable"])
        and int(row["input_a"])
        and int(row["input_b"])
    )


def check_binary_row(row, source):
    """Return a list of problems with one practice-data style row."""
    problems = []
    for field in BINARY_FIELDS:
        value = (row.get(field) or "").strip()
        if value == "":
            problems.append(f"{source}: missing/empty {field}")
        elif value not in ("0", "1"):
            problems.append(f"{source}: non-binary {field}={value!r}")
    return problems


def main():
    results = []

    # --- Supplied practice data -------------------------------------------
    with PRACTICE_DATA.open(newline="") as f:
        practice_rows = list(csv.DictReader(f))

    practice_problems = []
    seen_ids = set()
    for row in practice_rows:
        case_id = (row.get("case_id") or "").strip()
        if case_id in seen_ids:
            practice_problems.append(f"duplicate case_id {case_id}")
        seen_ids.add(case_id)
        practice_problems.extend(check_binary_row(row, case_id or "?"))
        if not check_binary_row(row, case_id or "?"):
            if int(row["expected_output"]) != expected_output(row):
                practice_problems.append(
                    f"{case_id}: expected_output disagrees with specified logic"
                )

    practice_ok = len(practice_rows) == 16 and not practice_problems
    print(
        f"{'PASS' if practice_ok else 'FAIL'} supplied practice data: "
        f"{len(practice_rows)} cases"
        + ("" if practice_ok else f"; problems: {practice_problems}")
    )

    # --- Verilog simulation results ---------------------------------------
    with SIM_RESULTS.open(newline="") as f:
        sim_rows = list(csv.DictReader(f))

    core_rows = [r for r in sim_rows if r["phase"] == "combinational"]
    reg_rows = [r for r in sim_rows if r["phase"] == "registered"]
    all_pass = all(
        r["result"] == "PASS" and r["expected_output"] == r["observed_output"]
        for r in sim_rows
    )
    core_ones = [r["test_id"] for r in core_rows if r["observed_output"] == "1"]
    log_text = SIM_LOG.read_text()
    log_ok = (
        "ALL TESTS PASSED" in log_text
        and "FAIL: 0" in log_text
        and not any(line.startswith("FAIL ") for line in log_text.splitlines())
    )

    sim_ok = (
        len(core_rows) == 16
        and len(reg_rows) == 5
        and all_pass
        and core_ones == ["T08"]
        and log_ok
    )
    print(
        f"{'PASS' if sim_ok else 'FAIL'} Verilog simulation results: "
        f"{len(core_rows)} combinational + {len(reg_rows)} registered checks, "
        f"output=1 only for {core_ones}"
    )

    by_id = {r["test_id"]: r for r in sim_rows}

    # T01: normal input (reset OFF, enable ON, both inputs 1 -> output 1).
    t08 = by_id.get("T08", {})
    normal_ok = t08.get("expected_output") == "1" and t08.get("observed_output") == "1"
    results.append(
        {
            "test_id": "T01",
            "test_case": "Normal input (practice case T08: reset=0 enable=1 input_a=1 input_b=1)",
            "expected": "output=1",
            "observed": f"output={t08.get('observed_output', '?')}",
            "pass_fail": "PASS" if normal_ok else "FAIL",
            "evidence": "results/simulation_log.txt (PASS T08) and results/simulation_results.csv",
        }
    )

    # T02: missing/empty input must be flagged, not silently replaced.
    missing_row = {
        "case_id": "SYN-MISSING",
        "reset": "0",
        "enable": "1",
        "input_a": "",
        "input_b": "1",
        "expected_output": "1",
    }
    missing_problems = check_binary_row(missing_row, "SYN-MISSING")
    missing_ok = any("missing/empty input_a" in p for p in missing_problems)
    results.append(
        {
            "test_id": "T02",
            "test_case": "Missing or empty input (synthetic row with empty input_a)",
            "expected": "input flagged as missing; no silent replacement",
            "observed": "; ".join(missing_problems) or "not flagged",
            "pass_fail": "PASS" if missing_ok else "FAIL",
            "evidence": "scripts/validate_simulation.py check_binary_row()",
        }
    )

    # T03: constraint violation - reset ON must force output 0 even when
    # enable and both inputs are 1 (practice case T16 / registered R02).
    t16 = by_id.get("T16", {})
    r02 = by_id.get("R02", {})
    constraint_ok = (
        t16.get("observed_output") == "0" and r02.get("observed_output") == "0"
    )
    results.append(
        {
            "test_id": "T03",
            "test_case": "Constraint violation (reset=1 with enable=1 input_a=1 input_b=1)",
            "expected": "output=0 (reset has highest priority)",
            "observed": (
                f"core output={t16.get('observed_output', '?')}, "
                f"registered output={r02.get('observed_output', '?')}"
            ),
            "pass_fail": "PASS" if constraint_ok else "FAIL",
            "evidence": "results/simulation_log.txt (PASS T16, PASS R02) and results/waveform.png",
        }
    )

    # T04: exhaustive combinational simulation.
    exhaustive_ok = len(core_rows) == 16 and all(
        r["result"] == "PASS" for r in core_rows
    )
    results.append(
        {
            "test_id": "T04",
            "test_case": "Exhaustive combinational simulation (all 16 input combinations)",
            "expected": "16/16 expected outputs match; output=1 only for T08",
            "observed": f"{sum(r['result'] == 'PASS' for r in core_rows)}/16 passed; output=1 for {core_ones}",
            "pass_fail": "PASS" if exhaustive_ok and core_ones == ["T08"] else "FAIL",
            "evidence": "results/simulation_results.csv and results/simulation_log.txt",
        }
    )

    # T05: registered timing scenarios.
    registered_ok = len(reg_rows) == 5 and all(
        r["result"] == "PASS" for r in reg_rows
    )
    results.append(
        {
            "test_id": "T05",
            "test_case": "Registered timing (normal, reset priority, on again, enable-low clear, input-low)",
            "expected": "registered outputs 1,0,1,0,0 after successive rising edges",
            "observed": "registered outputs "
            + ",".join(r["observed_output"] for r in reg_rows),
            "pass_fail": "PASS" if registered_ok else "FAIL",
            "evidence": "results/digital_controller.vcd and results/waveform.png",
        }
    )

    # T06: non-binary input must be flagged.
    nonbinary_row = {
        "case_id": "SYN-NONBINARY",
        "reset": "0",
        "enable": "1",
        "input_a": "2",
        "input_b": "1",
        "expected_output": "1",
    }
    nonbinary_problems = check_binary_row(nonbinary_row, "SYN-NONBINARY")
    nonbinary_ok = any("non-binary input_a" in p for p in nonbinary_problems)
    results.append(
        {
            "test_id": "T06",
            "test_case": "Non-binary input (synthetic row with input_a=2)",
            "expected": "input flagged as non-binary; no silent replacement",
            "observed": "; ".join(nonbinary_problems) or "not flagged",
            "pass_fail": "PASS" if nonbinary_ok else "FAIL",
            "evidence": "scripts/validate_simulation.py check_binary_row()",
        }
    )

    with VALIDATION_OUT.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "test_id",
                "test_case",
                "expected",
                "observed",
                "pass_fail",
                "evidence",
            ],
        )
        writer.writeheader()
        writer.writerows(results)

    for row in results:
        print(f"{row['pass_fail']} {row['test_id']} {row['test_case']}")

    overall_ok = practice_ok and sim_ok and all(
        r["pass_fail"] == "PASS" for r in results
    )
    print("ALL VALIDATION CASES PASSED" if overall_ok else "VALIDATION FAILED")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
