#!/usr/bin/env python3
"""Create realistic work-evidence images for the LinkedIn explanation post."""

import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def window(draw, title, dark=True):
    bg = "#1e1e2e" if dark else "#ffffff"
    bar = "#313244" if dark else "#e8edf3"
    text = "#cdd6f4" if dark else "#263238"
    draw.rectangle([0, 0, 1600, 1000], fill=bg)
    draw.rectangle([0, 0, 1600, 64], fill=bar)
    for i, color in enumerate(["#f38ba8", "#f9e2af", "#a6e3a1"]):
        x = 28 + i * 34
        draw.ellipse([x, 22, x + 20, 42], fill=color)
    draw.text((150, 18), title, font=font(SANS, 25), fill=text)


def code_image():
    image = Image.new("RGB", (1600, 1000), "#1e1e2e")
    draw = ImageDraw.Draw(image)
    window(draw, "tb_digital_controller.v  —  SWYNEX-Simulate-testbench")
    lines = [
        "// Self-checking testbench for SWYNEX Task 3: Simulate testbench.",
        "// Checks all 16 combinational combinations (T01-T16) and",
        "// five registered timing scenarios (R01-R05).",
        "",
        "`timescale 1ns / 1ps",
        "",
        "module tb_digital_controller;",
        "    reg clk, reset, enable, input_a, input_b;",
        "    wire core_output_y, registered_output_y;",
        "",
        "    digital_controller_core core_dut (",
        "        .reset(reset), .enable(enable),",
        "        .input_a(input_a), .input_b(input_b),",
        "        .output_y(core_output_y)",
        "    );",
        "",
        "    // Exhaustive combinational simulation",
        "    for (i = 0; i < 16; i = i + 1) begin",
        "        {reset, enable, input_a, input_b} = i[3:0];",
        "        #1;",
        "        expected = (~reset) & enable & input_a & input_b;",
        "        // compare expected vs observed, log PASS/FAIL",
        "    end",
        "",
        "    // Registered timing: normal, reset priority,",
        "    // output on again, enable-low clear, input-low",
        "    check_registered(1, 1'b1, \"registered normal input\");",
        "    check_registered(2, 1'b0, \"registered reset priority\");",
        "    check_registered(4, 1'b0, \"registered enable low clears\");",
    ]
    y = 92
    for number, line in enumerate(lines, start=1):
        draw.text((42, y), f"{number:>3}", font=font(MONO, 24), fill="#6c7086")
        color = "#a6e3a1" if line.startswith("//") else "#cdd6f4"
        if "expected =" in line or "check_registered" in line:
            color = "#f9e2af"
        draw.text((118, y), line, font=font(MONO, 25), fill=color)
        y += 30
    image.save(RESULTS / "linkedin_testbench_code.png")


def terminal_image():
    image = Image.new("RGB", (1600, 1000), "#11111b")
    draw = ImageDraw.Draw(image)
    window(draw, "Terminal  —  Icarus Verilog simulation")
    draw.rectangle([0, 64, 1600, 1000], fill="#11111b")
    lines = [
        ("$ make validate", "#89b4fa", True),
        ("iverilog -g2012 -o results/tb_digital_controller.vvp \\", "#cdd6f4", False),
        ("    rtl/digital_controller.v tb/tb_digital_controller.v", "#cdd6f4", False),
        ("vvp results/tb_digital_controller.vvp", "#cdd6f4", False),
        ("", "#cdd6f4", False),
        ("SWYNEX Task 3 - Simulate testbench", "#f9e2af", True),
        ("Logic: output_y = (~reset) & enable & input_a & input_b", "#cdd6f4", False),
        ("PASS T01 core reset=0 enable=0 a=0 b=0 expected=0 observed=0", "#a6e3a1", False),
        ("PASS T08 core reset=0 enable=1 a=1 b=1 expected=1 observed=1", "#a6e3a1", True),
        ("PASS T16 core reset=1 enable=1 a=1 b=1 expected=0 observed=0", "#a6e3a1", False),
        ("PASS R01 registered normal input expected=1 observed=1", "#a6e3a1", False),
        ("PASS R02 registered reset priority expected=0 observed=0", "#a6e3a1", False),
        ("PASS R03 registered output on again expected=1 observed=1", "#a6e3a1", False),
        ("PASS R04 registered enable low clears expected=0 observed=0", "#a6e3a1", False),
        ("PASS R05 registered input low expected=0 observed=0", "#a6e3a1", False),
        ("CHECKS: 21 PASS: 21 FAIL: 0", "#f9e2af", True),
        ("ALL TESTS PASSED", "#a6e3a1", True),
        ("", "#cdd6f4", False),
        ("PASS supplied practice data: 16 cases", "#a6e3a1", False),
        ("PASS Verilog simulation results: 16 combinational + 5 registered", "#a6e3a1", False),
        ("ALL VALIDATION CASES PASSED", "#a6e3a1", True),
    ]
    y = 92
    for line, color, bold in lines:
        draw.text(
            (44, y),
            line,
            font=font(MONO_BOLD if bold else MONO, 25),
            fill=color,
        )
        y += 40
    image.save(RESULTS / "linkedin_simulation_terminal.png")


def results_image():
    with (RESULTS / "simulation_results.csv").open(newline="") as f:
        rows = list(csv.reader(f))

    image = Image.new("RGB", (1600, 1000), "#ffffff")
    draw = ImageDraw.Draw(image)
    window(draw, "simulation_results.csv  —  expected vs observed", dark=False)

    columns = [150, 250, 120, 130, 140, 140, 190, 190, 140]
    headers = [
        "test_id",
        "phase",
        "reset",
        "enable",
        "input_a",
        "input_b",
        "expected",
        "observed",
        "result",
    ]
    x0, y0 = 60, 105
    row_h = 38

    x = x0
    draw.rectangle([x0, y0, x0 + sum(columns), y0 + row_h], fill="#1565c0")
    for header, width in zip(headers, columns):
        draw.text((x + 12, y0 + 7), header, font=font(SANS_BOLD, 21), fill="white")
        x += width

    for row_index, row in enumerate(rows[1:]):
        y = y0 + row_h * (row_index + 1)
        fill = "#eef5ff" if row_index % 2 == 0 else "#ffffff"
        if row[0] == "T08":
            fill = "#fff3cd"
        draw.rectangle([x0, y, x0 + sum(columns), y + row_h], fill=fill)
        x = x0
        for col_index, (value, width) in enumerate(zip(row, columns)):
            color = "#1b7a43" if value == "PASS" else "#263238"
            text_font = font(SANS_BOLD if value == "PASS" or row[0] == "T08" else SANS, 21)
            draw.text((x + 12, y + 7), value, font=text_font, fill=color)
            draw.line([x, y, x, y + row_h], fill="#cfd8e3", width=1)
            x += width
        draw.line([x0, y, x0 + sum(columns), y], fill="#cfd8e3", width=1)

    draw.text(
        (60, 945),
        "21 checks passed  •  output = 1 only for T08  •  registered outputs: 1, 0, 1, 0, 0",
        font=font(SANS_BOLD, 24),
        fill="#37474f",
    )
    image.save(RESULTS / "linkedin_simulation_results.png")


def main():
    code_image()
    terminal_image()
    results_image()
    print("Wrote LinkedIn evidence images to results/")


if __name__ == "__main__":
    main()
