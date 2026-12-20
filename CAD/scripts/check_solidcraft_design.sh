#!/usr/bin/env bash
# Measure a SolidCraft design or STEP file and fail if the kernel cannot measure a body.
# Usage: scripts/check_solidcraft_design.sh path/to/design.sc

set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <design.sc|part.step>" >&2
  exit 2
fi

if ! command -v solidcraft-cli >/dev/null 2>&1; then
  echo "solidcraft-cli is not on PATH" >&2
  exit 1
fi

solidcraft-cli eval "$1"
