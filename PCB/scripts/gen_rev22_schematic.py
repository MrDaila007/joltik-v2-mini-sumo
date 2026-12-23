#!/usr/bin/env python3
"""Apply the Rev 2.2 BOM decisions to both .kicad_sch in place (idempotent, symbol UUIDs kept).

Source: docs/design-decisions/rev22-bom-consolidation.md + owner scope change of 2026-12-22
(passives, Q1 and D1 stay on the bottom: a bottom-only 0805 100nF is not swapped).
Also adds the board power switch (docs/design-decisions/rev22-power-switch.md, all hand-soldered) to both variants
and renames the XT30 + net to BAT_RAW.
Also adds the flag-servo connectors on GP9 (journal/decisions/2026-12-22-rev22-servo-gp9.md): fit R16 (front-centre
sensor) OR use the servo, never both.
Do not rerun gen_rev21_schematic.py afterwards: it would drop these changes and relink the PCB.
"""
from __future__ import annotations

import re
import sys
import uuid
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

def sw_part(value, footprint, pins, mpn="", mfr="", lcsc=""):
    fields = {"Value": value, "Footprint": footprint, "Datasheet": "", "Description": mpn,
              "MPN": mpn, "Manufacturer": mfr, "LCSC": lcsc, **HAND}
    return fields, pins


R0603, C0603 = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric"
# Pin -> net. SW1: pin 2 = common, pins 1/3 = throws; the metal frame legs are unnumbered (unconnected) pads.
SWITCH = {
    "Q2": sw_part("AO4447A", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
                  {**{n: "BAT_RAW" for n in "123"}, "4": "PWR_G", **{n: "BAT_IN" for n in "5678"}},
                  "AO4447A", "Alpha & Omega Semiconductor", "C125867"),
    "SW1": sw_part("SW_PWR", "MiniSumo_Motor:SW_Slide_SPDT_Angled_KLS7-SS04-12F23",
                   {"1": "SW_ON", "2": "PWR_G", "3": "SW_OFF"}, "L-KLS7-SS04-12F23-EG4", "KLS Electronic"),
    "R31": sw_part("470k", R0603, {"1": "PWR_G", "2": "BAT_RAW"}, "0603WAF4703T5E", "UNI-ROYAL", "C23178"),
    "R32": sw_part("47k", R0603, {"1": "SW_ON", "2": "GND"}, "0603WAF4702T5E", "UNI-ROYAL", "C25819"),
    "R33": sw_part("1k", R0603, {"1": "SW_OFF", "2": "BAT_RAW"}, "0603WAF1001T5E", "UNI-ROYAL", "C21190"),
    "C40": sw_part("100nF 50V", C0603, {"1": "PWR_G", "2": "BAT_IN"}, "CC0603KRX7R9BB104", "YAGEO", "C14663"),
    "C41": sw_part("4.7uF 25V", "Capacitor_SMD:C_0805_2012Metric", {"1": "PWR_G", "2": "BAT_RAW"},
                   "CL21A475KAQNNNE", "Samsung", "C1779"),
}
# Flag servo (GND, V+, SIG), its external supply input (V+, GND) and the series resistor from GP9.
SERVO = {
    "J_SERVO1": sw_part("SERVO", "MiniSumo_Motor:PinHeader_1x03_Servo", {"1": "GND", "2": "SERVO_V", "3": "SERVO_SIG"}),
    "J_SERVO2": sw_part("SERVO_V IN", "MiniSumo_Motor:PinHeader_1x02_Servo", {"1": "SERVO_V", "2": "GND"}),
    "R34": sw_part("330R", R0603, {"1": "Net_R16_2", "2": "SERVO_SIG"}, "0603WAF3300T5E", "UNI-ROYAL", "C23138"),
}
FONT = "(effects (font (size 1.27 1.27)))"


def pin_offsets(pins):
    """pin number -> (dx, dy, angle) of its connection point; dy is in library (y up) coordinates."""
    half = (len(pins) + 1) // 2
    return {n: (-10.16 if i < half else 10.16, 2.54 * (half // 2 - i % half), 0 if i < half else 180)
            for i, n in enumerate(pins)}


def lib_symbol(name, prefix, pins):
    body = "".join(f'(pin passive line (at {x:.2f} {y:.2f} {a}) (length 2.54) (name "{n}" {FONT}) (number "{n}" {FONT}))'
                   for n, (x, y, a) in pin_offsets(pins).items())
    return (f'(symbol "{prefix}{name}" (pin_names (offset 0.254)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
            f'(property "Reference" "{name}" (at 0 10.16 0) {FONT})\n(property "Value" "{name}" (at 0 -10.16 0) {FONT})\n'
            f'(symbol "{name}_0_1" (rectangle (start -7.62 7.62) (end 7.62 -7.62) (stroke (width 0.254) (type default)) (fill (type background))))\n'
            f'(symbol "{name}_1_1" {body}))\n')


def new_id(*key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "/".join(("minisumo-rev22",) + key)))


def add_switch(text, variant):
    if '(lib_id "MiniSumo:Q2")' in text:
        return text
    # XT30 pin 1 label becomes BAT_RAW
    xt = re.search(r'\(lib_id "MiniSumo:XT30U"\)\s*\(at ([\d.]+) ([\d.]+)', text)
    pin1 = f'{float(xt[1]) - 10.16:.2f} {float(xt[2]):.2f}'
    text, n = re.subn(r'(\(global_label )"BAT_IN"(\s*\(shape bidirectional\)\s*\(at %s )' % re.escape(pin1), r'\1"BAT_RAW"\2', text)
    assert n == 1, "XT30U pin 1 label"
    return add_parts(text, variant, SWITCH, 700.0)


def add_parts(text, variant, parts, x0):
    if f'(lib_id "MiniSumo:{next(iter(parts))}")' in text:
        return text
    root = re.search(r'\(path "/([0-9a-f-]+)"', text)[1]
    out = []
    for i, (ref, (fields, pins)) in enumerate(parts.items()):
        x, y = x0 + (i % 2) * 50.8, 50.8 + (i // 2) * 30.48
        x, y = round(x / 2.54) * 2.54, round(y / 2.54) * 2.54
        props = "".join(f'(property "{k}" "{v}" (at {x:.2f} {y + (-12.7 if k == "Reference" else 12.7):.2f} 0) '
                        f'{"" if k in ("Reference", "Value") else "(hide yes) "}{FONT})\n'
                        for k, v in {"Reference": ref, **fields}.items())
        out.append(f'(symbol (lib_id "MiniSumo:{ref}") (at {x:.2f} {y:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom yes) '
                   f'(on_board yes) (dnp no) (uuid "{new_id(variant, ref)}")\n{props}'
                   + "".join(f'(pin "{n}" (uuid "{new_id(variant, ref, n)}"))' for n in pins)
                   + f'\n(instances (project "MiniSumo_{variant}" (path "/{root}" (reference "{ref}") (unit 1)))))\n')
        for n, (dx, dy, a) in pin_offsets(pins).items():
            side = "right" if dx < 0 else "left"
            out.append(f'(global_label "{pins[n]}" (shape bidirectional) (at {x + dx:.2f} {y - dy:.2f} {180 if dx < 0 else 0}) '
                       f'(effects (font (size 1.27 1.27)) (justify {side})) (uuid "{new_id(variant, ref, n, "label")}"))\n')
    libs = "".join(lib_symbol(ref, "MiniSumo:", pins) for ref, (_, pins) in parts.items())
    at = text.index("(lib_symbols") + len("(lib_symbols")
    text = text[:at] + "\n" + libs + text[at:]
    at = text.index("(sheet_instances")
    return text[:at] + "".join(out) + text[at:]


def add_library(lib, parts):
    text = lib.read_text()
    if f'(symbol "{next(iter(parts))}"' in text:
        return
    at = text.rindex(")")
    lib.write_text(text[:at] + "".join(lib_symbol(ref, "", pins) for ref, (_, pins) in parts.items()) + text[at:])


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
        text = add_switch(text, variant)
        text = add_parts(text, variant, SERVO, 800.0)
        add_library(sch.parent / "MiniSumo.kicad_sym", SWITCH)
        add_library(sch.parent / "MiniSumo.kicad_sym", SERVO)
        hand = sum("Assembly" in f for f in changes.values()) + len(SWITCH) + len(SERVO)
        assert len(re.findall(r'\(property "Assembly" "HAND"', text)) == hand
        assert all(f'(lib_id "MiniSumo:{r}")' in text for r in [*SWITCH, *SERVO])
        sch.write_text(text)
        print(f"{variant}: {len(changes)} symbols patched")


if __name__ == "__main__":
    main()
