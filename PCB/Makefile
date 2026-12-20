PCB_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c

.PHONY: env check-deps check-mcp skills agents erc drc bom fab pos quality smoke

env:
	$(PCB_ROOT)/scripts/install_env.sh

check-deps:
	$(PCB_ROOT)/scripts/check_deps.sh

check-mcp:
	source $(PCB_ROOT)/scripts/pcb-env.sh && python3 $(PCB_ROOT)/scripts/check_mcp.py

skills:
	$(PCB_ROOT)/scripts/install_skills.sh

agents:
	python3 $(PCB_ROOT)/scripts/write_agents.py

erc:
	@test -n "$(SCH)" || (echo "SCH=path/to/file.kicad_sch" >&2; exit 2)
	$(PCB_ROOT)/scripts/run_erc.sh "$(SCH)"

drc:
	@test -n "$(BOARD)" || (echo "BOARD=path/to/file.kicad_pcb" >&2; exit 2)
	$(PCB_ROOT)/scripts/run_drc.sh "$(BOARD)"

bom:
	@test -n "$(SCH)" || (echo "SCH=path/to/file.kicad_sch" >&2; exit 2)
	$(PCB_ROOT)/scripts/export_bom.sh "$(SCH)"

fab:
	@test -n "$(BOARD)" || (echo "BOARD=path/to/file.kicad_pcb" >&2; exit 2)
	$(PCB_ROOT)/scripts/export_fab.sh "$(BOARD)"

pos:
	@test -n "$(BOARD)" || (echo "BOARD=path/to/file.kicad_pcb" >&2; exit 2)
	$(PCB_ROOT)/scripts/export_pos.sh "$(BOARD)"

quality:
	@test -n "$(ERC)" && test -n "$(DRC)" || (echo "ERC=... DRC=..." >&2; exit 2)
	python3 $(PCB_ROOT)/scripts/quality_report.py "$(ERC)" "$(DRC)" "$(PCB_ROOT)/reports/review/quality.md"

smoke:
	source $(PCB_ROOT)/scripts/pcb-env.sh && python3 $(PCB_ROOT)/scripts/smoke_test.py
