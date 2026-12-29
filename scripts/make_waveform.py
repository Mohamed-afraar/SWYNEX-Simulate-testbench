#!/usr/bin/env python3
"""Render the registered-output waveform from the Icarus Verilog VCD dump."""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
VCD = ROOT / "results" / "digital_controller.vcd"
PNG_OUT = ROOT / "results" / "waveform.png"
SVG_OUT = ROOT / "results" / "waveform.svg"

SIGNALS = [
    "clk",
    "reset",
    "enable",
    "input_a",
    "input_b",
    "core_output_y",
    "registered_output_y",
]
LABELS = {
    "clk": "clk",
    "reset": "reset",
    "enable": "enable",
    "input_a": "input_a",
    "input_b": "input_b",
    "core_output_y": "core_output_y",
    "registered_output_y": "registered_output_y",
}
START_NS = 15.0
END_NS = 66.0


def parse_vcd(path):
    symbol_to_name = {}
    changes = {name: [] for name in SIGNALS}
    time_ps = 0
    in_definitions = True

    for raw_line in path.read_text().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if in_definitions:
            match = re.match(r"\$var\s+\w+\s+\d+\s+(\S+)\s+(\S+)", line)
            if match:
                symbol, name = match.groups()
                if name in SIGNALS and symbol not in symbol_to_name:
                    symbol_to_name[symbol] = name
            if line.startswith("$enddefinitions"):
                in_definitions = False
            continue

        if line.startswith("#"):
            time_ps = int(line[1:])
            continue
        if line.startswith("$"):
            continue

        # Scalar value change, for example: 1#  or 0(
        match = re.match(r"^([01xXzZ])(\S+)$", line)
        if not match:
            continue
        value, symbol = match.groups()
        name = symbol_to_name.get(symbol)
        if name is None:
            continue
        numeric = float(value) if value in ("0", "1") else float("nan")
        changes[name].append((time_ps / 1000.0, numeric))

    return changes


def value_at(changes, time_ns):
    value = float("nan")
    for change_time, change_value in changes:
        if change_time > time_ns:
            break
        value = change_value
    return value


def step_series(changes):
    points = [(START_NS, value_at(changes, START_NS))]
    for change_time, change_value in changes:
        if START_NS < change_time <= END_NS:
            points.append((change_time, points[-1][1]))
            points.append((change_time, change_value))
    points.append((END_NS, points[-1][1]))
    return [p[0] for p in points], [p[1] for p in points]


def main():
    changes = parse_vcd(VCD)

    fig, axes = plt.subplots(
        len(SIGNALS),
        1,
        sharex=True,
        figsize=(12, 6.8),
        gridspec_kw={"hspace": 0.25},
    )
    fig.patch.set_facecolor("white")

    for axis, signal in zip(axes, SIGNALS):
        times, values = step_series(changes[signal])
        axis.plot(times, values, color="#1565c0", linewidth=2)
        axis.set_xlim(START_NS, END_NS)
        axis.set_ylim(-0.25, 1.25)
        axis.set_yticks([0, 1])
        axis.set_ylabel(LABELS[signal], rotation=0, ha="right", va="center", fontsize=10)
        axis.grid(True, axis="x", color="#d7dee8", linewidth=0.7)
        axis.grid(True, axis="y", color="#edf1f6", linewidth=0.7)
        axis.tick_params(labelsize=9)
        for spine in axis.spines.values():
            spine.set_color("#b8c4d4")

    axes[-1].set_xlabel("Time (ns)")
    axes[-1].set_xticks(range(15, 67, 5))
    fig.suptitle(
        "Digital controller registered simulation waveform (Icarus Verilog VCD)",
        fontsize=13,
        fontweight="bold",
    )
    fig.text(
        0.5,
        0.02,
        "Inputs change on falling edges; registered_output_y updates after rising edges: 1, 0, 1, 0, 0",
        ha="center",
        fontsize=10,
        color="#37474f",
    )
    fig.subplots_adjust(left=0.19, right=0.98, top=0.92, bottom=0.10)
    fig.savefig(PNG_OUT, dpi=200)
    fig.savefig(SVG_OUT)
    print(f"Wrote {PNG_OUT}")
    print(f"Wrote {SVG_OUT}")


if __name__ == "__main__":
    main()
