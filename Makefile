PYTHON ?= python3
IVERILOG ?= iverilog
VVP ?= vvp

.PHONY: all sim validate waveform clean

all: validate waveform

sim:
	mkdir -p results
	$(IVERILOG) -g2012 -o results/tb_digital_controller.vvp rtl/digital_controller.v tb/tb_digital_controller.v
	$(VVP) results/tb_digital_controller.vvp > results/simulation_log.txt; status=$$?; cat results/simulation_log.txt; exit $$status

validate: sim
	$(PYTHON) scripts/validate_simulation.py

waveform: sim
	$(PYTHON) scripts/make_waveform.py

clean:
	rm -f results/tb_digital_controller.vvp
