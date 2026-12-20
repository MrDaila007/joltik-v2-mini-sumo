#!/usr/bin/env bash
set -euo pipefail
PCB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=pcb-env.sh
source "$PCB_ROOT/scripts/pcb-env.sh"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <project-name> [parent-dir]" >&2
  exit 2
fi

NAME="$1"
PARENT="${2:-$PCB_ROOT/hardware/pcb}"
DEST="$PARENT/$NAME"
mkdir -p "$DEST"

python3 - "$DEST" "$NAME" <<'PY'
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(os.environ["PCB_ROOT"]) / "scripts"))
from mcp_client import StdioMcp

dest, name = sys.argv[1], sys.argv[2]
client = StdioMcp(
    ["node", os.environ["KICAD_MCP_SERVER"]],
    env={"KICAD_PYTHON": os.environ["KICAD_PYTHON"]},
    timeout=90,
)
try:
    client.initialize()
    result = client.call("create_project", {"path": dest, "name": name})
    print(json.dumps(result, indent=2, ensure_ascii=False))
finally:
    client.close()
PY

python3 "$PCB_ROOT/scripts/write_lib_tables.py" "$DEST"
echo "created $DEST"
