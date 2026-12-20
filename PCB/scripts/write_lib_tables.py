#!/usr/bin/env python3
"""Write project library tables that resolve through KiCad 10 path variables."""

from __future__ import annotations

import sys
from pathlib import Path

SYMBOL_LIBS = ["Device", "Connector", "Connector_Generic", "power"]
FOOTPRINT_LIBS = [
    "Resistor_SMD",
    "Capacitor_SMD",
    "LED_SMD",
    "Connector_PinHeader_2.54mm",
]


def write_tables(project_dir: Path) -> None:
    sym = ["(sym_lib_table", "\t(version 7)"]
    for name in SYMBOL_LIBS:
        sym.append(
            f'\t(lib (name "{name}") (type "KiCad") (uri "${{KICAD10_SYMBOL_DIR}}/{name}.kicad_sym") (options "") (descr ""))'
        )
    sym.append(")")
    fp = ["(fp_lib_table", "\t(version 7)"]
    for name in FOOTPRINT_LIBS:
        fp.append(
            f'\t(lib (name "{name}") (type "KiCad") (uri "${{KICAD10_FOOTPRINT_DIR}}/{name}.pretty") (options "") (descr ""))'
        )
    fp.append(")")
    (project_dir / "sym-lib-table").write_text("\n".join(sym) + "\n", encoding="utf-8")
    (project_dir / "fp-lib-table").write_text("\n".join(fp) + "\n", encoding="utf-8")


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: write_lib_tables.py <project-dir>", file=sys.stderr)
        return 2
    write_tables(Path(sys.argv[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
