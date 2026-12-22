#!/usr/bin/env python3
"""Apply the Rev 2.2 BOM decisions to both .kicad_sch in place (idempotent, symbol UUIDs kept).

Source: docs/design-decisions/rev22-bom-consolidation.md + owner scope change of 2026-12-22
(passives, Q1 and D1 stay on the bottom: a bottom-only 0805 100nF is not swapped).
Do not rerun gen_rev21_schematic.py afterwards: it would drop these changes and relink the PCB.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

BOARDS = Path(__file__).resolve().parents[1] / "boards"


def part(mpn, mfr, lcsc, **extra):
    return {"MPN": mpn, "Description": mpn, "Manufacturer": mfr, "LCSC": lcsc, **extra}


C100N = part("CC0603KRX7R9BB104", "YAGEO", "C14663", Value="100nF 50V", Footprint="Capacitor_SMD:C_0603_1608Metric")
R10K = part("0603WAF1002T5E", "UNI-ROYAL", "C25804", Footprint="Resistor_SMD:R_0603_1608Metric")
KEY = part("TS-1187A-B-A-B", "XKB Connection", "C318884", Footprint="Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A")
HAND = {"Assembly": "HAND"}  # top-side part that JLCPCB must not place

COMMON = {
    "C32": part("CL31A106KBHNNNE", "Samsung", "C13585"),
    "R2": R10K, "R8": R10K, "KEY1": KEY, "KEY3": KEY,
    "C11": HAND, "C13": HAND,
}
CHANGES = {
    "TA6586": {**COMMON, "C31": C100N, "Q1": part("MMBT3904", "JSCJ", "C20526")},
    "DRV8874": {
        **COMMON, "C19": C100N, "C21": C100N,
        "C18": part("CL21B223KBANNNC", "Samsung", "C1729"),
        "C20": part("CL21B223KBANNNC", "Samsung", "C1729"),
        "D1": part("SMBJ15A", "hongjiacheng", "C19077569"),
        "U6": HAND, "U7": HAND,
    },
}


def block_end(text: str, start: int) -> int:
    depth = 0
    for i in range(start, len(text)):
        depth += {"(": 1, ")": -1}.get(text[i], 0)
        if depth == 0:
            return i + 1
    sys.exit("unbalanced s-expression")


def patch(text: str, ref: str, fields: dict) -> str:
    found = re.search(r'\(symbol\s+\(lib_id "MiniSumo:%s"\)' % re.escape(ref), text)
    if not found:
        sys.exit(f"symbol {ref} not found")
    end = block_end(text, found.start())
    block = text[found.start():end]
    for name, value in fields.items():
        block, n = re.subn(r'(\(property "%s" )"[^"]*"' % name, lambda m: f'{m[1]}"{value}"', block)
        if n == 0:
            if name != "Assembly":
                sys.exit(f"{ref}: property {name} missing")
            at = re.search(r'\(property "LCSC" "[^"]*"\s+\(at ([^)]*)\)', block)
            new = (f'(property "{name}" "{value}"\n\t\t\t(at {at[1]})\n\t\t\t(hide yes)\n'
                   '\t\t\t(effects (font (size 1.27 1.27)))\n\t\t)\n\t\t')
            pin = block.index('(pin "')
            block = block[:pin] + new + block[pin:]
    return text[:found.start()] + block + text[end:]


def main():
    for variant, changes in CHANGES.items():
        sch = BOARDS / variant / f"MiniSumo_{variant}.kicad_sch"
        text = sch.read_text()
        for ref, fields in changes.items():
            text = patch(text, ref, fields)
        text = text.replace('(rev "2.1")', '(rev "2.2")').replace(f'(title "MiniSumo {variant} Rev 2.1")', f'(title "MiniSumo {variant} Rev 2.2")')
        assert all(f'"{f["LCSC"]}"' in text for f in changes.values() if "LCSC" in f)
        assert text.count('(property "Assembly" "HAND"') == sum("Assembly" in f for f in changes.values())
        sch.write_text(text)
        print(f"{variant}: {len(changes)} symbols patched")


if __name__ == "__main__":
    main()
