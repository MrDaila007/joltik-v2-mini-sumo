#!/usr/bin/env bash
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pcb-env.sh
source "$PCB_ROOT/scripts/pcb-env.sh"

fail=0
check() {
  local label="$1"
  shift
  if "$@" >/tmp/pcb-check.out 2>/tmp/pcb-check.err; then
    printf 'OK   %s\n' "$label"
  else
    printf 'FAIL %s\n' "$label"
    cat /tmp/pcb-check.err >&2 || true
    fail=1
  fi
}

check "python3" python3 --version
check "node" node --version
check "java" java -version
check "kicad-cli" kicad-cli version
check "ngspice" ngspice --version
check "skidl" "$PCB_ROOT/.venv/bin/python" -c "import skidl"
check "kibot" kibot --version
check "kikit" kikit --version
check "freerouting-jar" test -f "$FREEROUTING_JAR"
check "kicad-mcp-dist" test -f "$KICAD_MCP_SERVER"
check "kicad-mcp-python" test -x "$KICAD_PYTHON"
check "skills" test -f "$PCB_ROOT/.agents/skills/pcb-design-workflow/SKILL.md"
check "codex-agents" test -f "$PCB_ROOT/.codex/agents/pcb-lead.toml"

exit "$fail"
