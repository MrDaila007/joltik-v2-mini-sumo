#!/usr/bin/env python3
"""Generate hand-soldering placement checklists per board.

Run from PCB/fab:  python3 selfbuild/make_checklists.py
Reads quote_split/<B>/assembly/ (BOM_full, JLCPCB_CPL_SMD, handsolder_THT, DNP)
and writes selfbuild/checklist_<B>.md. Every BOM_full row lands in exactly one section.
"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

FAB = Path(__file__).resolve().parent.parent
QUOTE = FAB / "quote_split"
OUT = FAB / "selfbuild"
BOARDS = ["TA6586", "DRV8874"]

S_BOTTOM = "Bottom side SMD (solder by hand)"
S_TOP_HAND = "Top side SMD (solder by hand)"
S_TOP = "Top side SMD placed by JLCPCB (do not solder, inspect only)"
S_THT = "Through-hole / modules / hand parts"
S_DNP = "Do not populate"
S_UNCL = "Unclassified - check"
SECTIONS = [S_BOTTOM, S_TOP_HAND, S_THT, S_TOP, S_DNP, S_UNCL]

POLARITY_RE = re.compile(r"^(D|LED|Q|U)\d")  # diodes, LEDs, transistors, ICs


GP9_RULE = [
    "## GP9: choose ONE build before soldering (never both)", "",
    "| Build | Fit | Leave OPEN | Firmware |",
    "|---|---|---|---|",
    "| SERVO (default) | R34, J_SERVO1, J_SERVO2 | R16 | Arduino and Zephyr defaults |",
    "| CENTRE SENSOR | R16 | R34, J_SERVO1, J_SERVO2 | Arduino: `#define GP9_CENTRE_SENSOR`; Zephyr: `make GP9=sensor` |", "",
    "With R16 and R34 both fitted, or R16 fitted with servo firmware, GP9 fights the U16 output. "
    "The tables below list every footprint of both builds.", "",
]


# Pad numbers checked on the board files: JP1 1 = 3.3V, 2 = FC_VSEL, 3 = +5V; JP2 1 = +5V, 2 = MCU_5V; XT30U 1 = BAT_RAW, 2 = GND.
JUMPERS = [
    "## Solder jumpers (bottom side, open as delivered)", "",
    "- [ ] **JP2: bridge it for battery operation.** It is the only battery feed to the RP2040-Zero; left open, the MCU, sensor buffers and OLED are unpowered on battery.",
    "- [ ] **USB isolation rule.** With JP2 bridged the module ties USB 5V to the board +5V rail with no diode, and USB back-feeds "
    "through the buck high-side body diode to the battery-side rail, so **the motors can run from the USB port**.",
    "  - Program over USB only with the battery disconnected or SW1 OFF. USB then powers sensors and LEDs; by estimate about 4 V can also reach the XT30 pins.",
    "  - **No motor tests and no start command on USB power only.**",
    "  - Motor tests with USB serial connected, or any USB-only service: open JP2 first (the battery then powers +5V, USB powers only the module). Bridge it again for matches.",
    "- [ ] **JP1 FC_VSEL, CENTRE SENSOR build only** (together with the R16/R34 rule above): bridge 1-2 for a 3.3 V sensor, "
    "or 2-3 for a 5 V sensor (Cytron MAKER-OBJECT needs 5 V: 2-3). Never all three pads. SERVO build: leave open. "
    "Check the voltage at 5V_SEN pin 14 before plugging the sensor in.", "",
]
START_MODULE = [
    "## Start module", "",
    "- [ ] **Any start module: build in level mode**, `START_MODULE_LEVEL=1` (Arduino) / `CONFIG_JOLTIK_START_MODULE_LEVEL=y` (Zephyr). "
    "Edge mode (the default) has no wired start in a match build; KEY3 works only in a bench build (`JOLTIK_BENCH` / `CONFIG_JOLTIK_BENCH=y`, 5 s countdown).",
    "- [ ] In level mode the module is the only start: the onboard receiver ignores START and programming, STOP still works (stored command, default 4).",
    "- [ ] Power the module from our 3.3 V. It keeps STARTED in EEPROM, and a level active at robot boot never starts the robot: stop and reset the module by the referee procedure (STOP, then power cycle) before a round.",
    "- [ ] **startmodule.com prebuilt module** (push-pull, active-high, HIGH = started): replace R8 with a 10k pull-down from START to GND "
    "(START_MODULE pins 3 and 2) and build with `START_ACTIVE_LOW=0` / `CONFIG_JOLTIK_START_ACTIVE_HIGH=y`. **Do not use KEY3 in that build.** "
    "With R8 in place a lost signal wire starts the robot.",
    "- [ ] **The module cable must swap pins 1 and 3**: module JP1 is 1=START, 2=GND, 3=VCC_IN; START_MODULE here is 1=3V3, 2=GND, 3=START.",
    "- [ ] Another module with an active-low / open-collector output works with R8 as fitted: `START_ACTIVE_LOW=1` (Arduino) / `CONFIG_JOLTIK_START_ACTIVE_LOW=y` (Zephyr).",
    "- [ ] In level mode the polarity must be set explicitly, otherwise the build fails.",
    "- [ ] Check the module supply voltage before plugging in: header pin 1 is 3.3 V. GP4 is not 5 V tolerant, so a module powered "
    "from 5 V must not drive the line above 3.3 V.",
    "- [ ] KEY3 shorts START to GND: never press KEY3 while a push-pull start module drives the line high.",
    "- [ ] With motors unloaded, test start, stop and an unplugged signal wire.", "",
]
IR_REMOTE = [
    "## IR remote (RC5, startmodule.com protocol)", "",
    "- [ ] The onboard receiver uses the standard robot-sumo start module remote. Program the STOP command (address 0x0B) after power-on, "
    "holding the button (two equal frames are needed): two long cyan flashes = stored, fast magenta blinking = save failed. Unprogrammed: STOP = 4, START = 5.",
    "- [ ] No resume after a reset or brownout (deliberate deviation from the reference module): the robot waits for a new start.",
    "- [ ] START (address 0x07, STOP + 1) moves at once. STOP is final: red blink until the power is cycled.",
    "- [ ] With motors unloaded, test programming, start, stop and a power cycle.",
    "- [ ] Tactic remote (NEC, 17-key): keys 1-4 before the start only, the LED flashes the number. The key codes are assumed: "
    "check them in the `IR: NEC` log before relying on them.",
    "- [ ] KEY1: short press = next tactic, any press while running = stop. Holding it starts the robot only in a bench build: never use a bench build in a match.", "",
]
MOTOR_LIMITS = {
    "TA6586": "- [ ] **TA6586 board: 2S only** (no rail clamp).",
    "DRV8874": "- [ ] DRV8874 board: 2S or 3S; check the exact motors and pack before using 3S.",
}
MOTOR_RULE = ("- [ ] Motor rating must match the pack: the bridges apply pack voltage (8.4 V full 2S, 12.6 V full 3S). "
              "6 V motors on 8.4 V are overdriven: limit PWM in firmware or use motors rated for the pack.")
OLED_STACK = [
    "## OLED over C11/C13", "",
    "- [ ] Solder C11/C13 (10.5 mm cans) before the OLED socket.",
    "- [ ] Put Kapton tape on both can tops.",
    "- [ ] Mount the OLED on the 11 mm socket stack (module underside at least 11 mm above the board), not on its short stock header.", "",
]
# Track clearances measured on the board files: DRV8874 RX (top) and MCU_5V (bottom), TA6586 TX (top) and RX (bottom).
MOUNT_WASHERS = {"TA6586": "TX (top) and RX (bottom)", "DRV8874": "RX (top) and MCU_5V (bottom)"}
PASTE_WARNING = ("Do **not** run \"Update footprints from library\" on C11/C13/U6/U7 in KiCad: it restores the removed paste openings.")


# Q2 gate (PWR_G) reaches GND through R32 47k when SW1 is ON, so "open" means "no short", not infinite resistance.
XT30_SOLDERING = [
    "## Soldering XT30", "",
    "Pad 2 (GND) is solidly joined to the planes on all layers, pad 1 to the large BAT_RAW pours. A cold joint here causes resets under motor load.", "",
    "- [ ] Use a 70-100 W iron with a large chisel tip and preheat the board (hot plate or hot air, about 100-120 C).",
    "- [ ] Check that both joints wet the pad and the pin all round, on both sides where visible.",
    "- [ ] Strain-relieve the pigtail (cable tie or glue).", "",
]
XT30_CHECKS = [
    "## After soldering XT30 and SW1 (battery disconnected)", "",
    "Look for solder bridges, then check with a multimeter. Capacitors may make it beep or drift for a moment.", "",
    "- [ ] XT30 GND pin to BAT_RAW (XT30 + pin): open (no short).",
    "- [ ] PWR_G (SW1 middle pin) to GND, SW1 OFF: open (no short). With SW1 ON it reads about 47k (R32), which is correct.",
    "- [ ] SW1 frame legs: no continuity to BAT_RAW, BAT_IN or GND.",
    "- [ ] Before first power: check the pigtail polarity with a meter (battery + to the XT30U pad marked + on the silk, pad 1, nearer the ON text). "
    "There is NO reverse-polarity protection: a swapped pigtail destroys the board.", "",
]
DRV_ORDER = [
    "## Soldering order (DRV8874)", "",
    "Solder U6/U7 first, then the bottom parts (C9/C10 sit under the drivers).", "",
    "- [ ] Exposed pad: a small paste dot (not a full-pad print) and flux, on the hot plate (hot air from the top alone is too slow: the pad is tied to planes).",
    "- [ ] Check the leads for opens and bridges, then pad 17 to GND (TP4): near 0 ohm.", "",
]


def die(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    raise SystemExit(1)


def read_csv(path, required):
    if not path.is_file():
        die(f"missing file {path}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in required if c not in (reader.fieldnames or [])]
        if missing:
            die(f"{path.name}: missing columns {missing}; header is {reader.fieldnames}")
        return [{k: (v or "").strip() for k, v in row.items()} for row in reader]


def nat(s):
    """Natural sort key: R2 < R10, and '3.3V_SEN' sorts by its number parts."""
    return [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.split(r"(\d+)", s) if p]


def esc(s):
    return s.replace("|", "\\|") if s else ""


def classify(bom, cpl, hand, dnp, board):
    out = {s: [] for s in SECTIONS}
    for row in bom:
        d = row["Designator"]
        cls = row["Class"].upper()
        if d in dnp or cls == "DNP":
            sec = S_DNP
        elif d in hand or cls == "HAND":
            if hand.get(d, {}).get("Note", "").startswith("SMD:"):
                sec = S_BOTTOM if row["Side"].upper() == "B" else S_TOP_HAND
            else:
                sec = S_THT
        elif d in cpl:
            layer = cpl[d]["Layer"].lower()
            if layer not in ("top", "bottom"):
                die(f"{board}: {d} has unknown CPL Layer '{cpl[d]['Layer']}'")
            if layer != "top":
                die(f"{board}: {d} is factory-placed on the bottom; Rev 2.2 is top-only")
            sec = S_TOP
            side_bom = {"F": "top", "B": "bottom"}.get(row["Side"].upper())
            if side_bom and side_bom != layer:
                print(f"WARN {board}: {d} BOM Side={row['Side']} but CPL Layer={cpl[d]['Layer']}; CPL used")
        else:
            sec = S_UNCL
        if d in cpl and sec != S_TOP:
            print(f"WARN {board}: {d} is in CPL but classified as {sec} (DNP/hand list wins)")
        out[sec].append(row)
    return out


def is_polarized(row):
    d, v, fp = row["Designator"], row["Value"], row["Footprint"]
    return bool(POLARITY_RE.match(d) or "CP_Elec" in fp or "LED" in v.upper() or "LED" in fp.upper())


def smd_table(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["Value"], r["Footprint"])].append(r)
    lines = ["| Done | Value | Package | Qty | Designators | LCSC | Polarity |",
             "|---|---|---|---|---|---|---|"]
    entries = []
    for (value, fp), grp in groups.items():
        ds = sorted((r["Designator"] for r in grp), key=nat)
        lcsc = "/".join(sorted({r["LCSC"] for r in grp if r["LCSC"]})) or "-"
        pol = "YES" if any(is_polarized(r) for r in grp) else ""
        entries.append((nat(ds[0]), value, fp, ds, lcsc, pol))
    for _, value, fp, ds, lcsc, pol in sorted(entries, key=lambda e: e[0]):
        lines.append(f"| [ ] | {esc(value)} | {esc(fp)} | {len(ds)} | {', '.join(ds)} | {esc(lcsc)} | {pol} |")
    return lines


def part_table(rows, hand, extra_cols=False):
    if extra_cols:
        lines = ["| Done | Designator | Value | Package | Class | LCSC | Side |",
                 "|---|---|---|---|---|---|---|"]
    else:
        lines = ["| Done | Designator | Value | Package | LCSC | Note |",
                 "|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: nat(r["Designator"])):
        if extra_cols:
            lines.append(f"| [ ] | {r['Designator']} | {esc(r['Value'])} | {esc(r['Footprint'])} | "
                         f"{r['Class']} | {esc(r['LCSC']) or '-'} | {r['Side']} |")
        else:
            note = hand.get(r["Designator"], {}).get("Note", "")
            lines.append(f"| [ ] | {r['Designator']} | {esc(r['Value'])} | {esc(r['Footprint'])} | "
                         f"{esc(r['LCSC']) or '-'} | {esc(note)} |")
    return lines


def dnp_table(rows):
    lines = ["| Designator | Value | Package | LCSC |", "|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: nat(r["Designator"])):
        lines.append(f"| {r['Designator']} | {esc(r['Value'])} | {esc(r['Footprint'])} | {esc(r['LCSC']) or '-'} |")
    return lines


def build(board):
    asm = QUOTE / board / "assembly"
    bom = read_csv(asm / f"{board}_BOM_full.csv", ["Designator", "Class", "Value", "Footprint", "LCSC", "Side"])
    cpl_rows = read_csv(asm / f"{board}_JLCPCB_CPL_SMD.csv", ["Designator", "Layer"])
    hand_rows = read_csv(asm / f"{board}_handsolder_THT.csv", ["Designator", "Value", "Footprint", "Note"])
    dnp_rows = read_csv(asm / f"{board}_DNP.csv", ["Designator", "Value", "Footprint", "LCSC"])
    cpl = {r["Designator"]: r for r in cpl_rows}
    hand = {r["Designator"]: r for r in hand_rows}
    dnp = {r["Designator"] for r in dnp_rows}

    sec = classify(bom, cpl, hand, dnp, board)
    counts = {s: len(sec[s]) for s in SECTIONS}
    total = sum(counts.values())
    if total != len(bom):
        die(f"{board}: section total {total} != BOM_full rows {len(bom)} ({counts})")

    lines = [f"# Hand-soldering checklist: {board}", "",
             f"Generated by `PCB/fab/selfbuild/make_checklists.py` from `quote_split/{board}/assembly/`. "
             "Regenerate instead of editing.", "",
             f"Parts: {len(bom)} BOM rows. " + ", ".join(f"{s}: {counts[s]}" for s in SECTIONS), ""]
    refs = {r["Designator"] for r in bom}
    assert {"R16", "R34", "J_SERVO1", "J_SERVO2"} <= refs, f"{board}: GP9 rule names a missing part"
    lines += GP9_RULE
    lines += JUMPERS
    lines += START_MODULE
    lines += IR_REMOTE
    lines += ["## Motor and pack limits", "", MOTOR_LIMITS[board], MOTOR_RULE, ""]
    lines += ["## Mounting", "",
              f"- [ ] Bottom-left mounting hole (nearest RX/TX, board position x 108.6, y 109.75): **nylon washers** under the screw head and on the bottom. "
              f"{MOUNT_WASHERS[board]} tracks pass under the hardware, and scraped mask would short them to the screw. Applies to both boards.",
              "- [ ] A washer under the board lifts it: fit the same thickness at all four holes and re-check the cover fit.", ""]
    lines += OLED_STACK
    lines += [PASTE_WARNING, ""]
    if board == "DRV8874":
        lines += DRV_ORDER
    lines += XT30_SOLDERING
    lines += XT30_CHECKS
    lines += [f"## {S_BOTTOM}", "", *smd_table(sec[S_BOTTOM]), ""]
    lines += ["**R31 470k and R32 47k must not be swapped** (swapped, the power switch Q2 stays off or partly on and overheats). "
              f"Find them by reference on `assembly_{board}_bottom.pdf`. Solder Q2 and C40 before fitting SW1, "
              "put Kapton tape under SW1, and check that the SW1 frame has no continuity to BAT_RAW, BAT_IN or GND.", ""]
    lines += [f"## {S_TOP_HAND}", "", *smd_table(sec[S_TOP_HAND]), ""]
    lines += ["The stencil has no openings for these parts (JLCPCB does not place them): apply solder paste or solder by hand"
              + (", including paste on the U6/U7 exposed pads." if board == "DRV8874" else "."), ""]
    if board == "DRV8874":
        lines += ["R18/R19 are factory-placed 2.2k (for DRV8874). If DRV8876 is fitted as U6/U7, rework R18/R19 to 1.2k (LCSC C22765): ITRIP about 1.25 A, keeps the DRV8876 out of thermal shutdown in a long stall (see PCB/reports/review/2026-12-24-drv-thermal-experiment.md).", ""]
    lines += [f"## {S_THT}", "", *part_table(sec[S_THT], hand), ""]
    lines += [f"## {S_TOP}", "", *smd_table(sec[S_TOP]), ""]
    lines += [f"## {S_DNP}", "", *dnp_table(sec[S_DNP]), ""]
    lines += ["R9/R10 (4.7k I2C pull-ups) stay unfitted: the OLED module supplies the pull-ups. "
              "Without the OLED, fit R9/R10, or the INA237 on the same bus will not answer.", ""]
    lines += [f"## {S_UNCL}", ""]
    lines += part_table(sec[S_UNCL], hand, extra_cols=True) if sec[S_UNCL] else ["None.", ""]
    lines += [""] if sec[S_UNCL] else []

    OUT.mkdir(exist_ok=True)
    path = OUT / f"checklist_{board}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path, counts, len(bom)


def main():
    for board in BOARDS:
        path, counts, n_bom = build(board)
        print(f"{board} -> {path}")
        for s in SECTIONS:
            print(f"  {s}: {counts[s]}")
        print(f"  total: {sum(counts.values())} (BOM_full rows: {n_bom}) OK")


if __name__ == "__main__":
    main()
