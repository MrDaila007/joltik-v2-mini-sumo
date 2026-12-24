#!/usr/bin/env python3
"""Rev 2.2 owner purchase list (hand-solder parts) for 2 x TA6586 + 2 x DRV8874.

Run from PCB/fab:  python3 selfbuild/make_purchase_rev22.py
Reads the hand-solder and DNP lists of both boards, prices from the old Rev 2.1
list (same LCSC code only), writes purchase_rev22.csv and purchase_rev22.md.
"""
import csv
import math
import re
from collections import Counter
from pathlib import Path

FAB = Path(__file__).resolve().parent.parent  # PCB/fab
SELF = FAB / "selfbuild"
BOARDS = {
    "TA6586": FAB / "quote_split/TA6586/assembly",
    "DRV8874": FAB / "quote_split/DRV8874/assembly",
}
BOARDS_COUNT = 2  # boards of each type
OLD = SELF / "purchase_LCSC.csv"
OUT_CSV = SELF / "purchase_rev22.csv"
OUT_MD = SELF / "purchase_rev22.md"
PASSIVE_RE = re.compile(r"_(0402|0603|0805|1206)_")
PASSIVE_MOQ = 100
DRV8876_CODE = "C575551"
R1K_CODE = "C22765"  # 1.2k: ITRIP ~1.25 A keeps DRV8876 below thermal shutdown (2026-12-24-drv-thermal-experiment.md)
OUT_FIELDS = ["LCSC", "Value", "Package", "Qty_TA6586", "Qty_DRV8874", "Order_qty",
              "Unit_USD", "Line_USD", "Refs_TA6586", "Refs_DRV8874", "Note"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_dnp(board):
    return {r["Designator"] for r in read_csv(BOARDS[board] / f"{board}_DNP.csv")}


def load_hand(board):
    dnp = load_dnp(board)
    rows = []
    for r in read_csv(BOARDS[board] / f"{board}_handsolder_THT.csv"):
        if r["Designator"] in dnp:
            continue
        rows.append(r)
    return rows


def load_old():
    old = {}
    old_ref_code = {}
    for r in read_csv(OLD):
        code = r["LCSC"].strip()
        if code:
            old[code] = r
        for col in ("Refs_TA6586", "Refs_DRV8874"):
            for ref in r[col].split():
                if code:
                    old_ref_code.setdefault(ref, set()).add(code)
    return old, old_ref_code


def price_of(old_row):
    v = (old_row or {}).get("Unit_USD_2TA_2DRV", "").strip()
    return float(v) if v else None


def build():
    old, old_ref_code = load_old()
    groups = {}  # key -> dict
    order = []
    for board in BOARDS:
        for r in load_hand(board):
            code = r["LCSC"].strip()
            key = ("code", code) if code else ("vp", r["Value"], r["Footprint"])
            if key not in groups:
                groups[key] = {"value": r["Value"], "pkg": r["Footprint"], "lcsc": code,
                               "TA6586": [], "DRV8874": [], "hand_note": r["Note"]}
                order.append(key)
            groups[key][board].append(r["Designator"])

    rows = []
    for key in order:
        g = groups[key]
        qta, qdrv = len(g["TA6586"]), len(g["DRV8874"])
        need = BOARDS_COUNT * (qta + qdrv)
        code = g["lcsc"]
        pkg = g["pkg"]
        notes = []
        if pkg.startswith("Wire_PTH"):
            order_qty = 0
            notes.append("PCB wire pads, nothing to buy")
        elif PASSIVE_RE.search(pkg):
            order_qty = math.ceil(need / PASSIVE_MOQ) * PASSIVE_MOQ
        else:
            order_qty = need + 1
        old_row = old.get(code) if code else None
        unit = price_of(old_row)
        if code:
            if old_row and old_row["Notes"].strip():
                notes.append("old list: " + old_row["Notes"].strip())
            if unit is None and "price unknown" not in " ".join(notes):
                notes.append("price unknown")
        else:
            hints = sorted(old_ref_code.get(ref, set()) for ref in g["TA6586"] + g["DRV8874"])
            hint = {c for s in hints for c in s}
            notes.append("no LCSC code in hand list" + (f"; old list hint {', '.join(sorted(hint))} (price not used)" if hint else "")
                         + "; price unknown" if not pkg.startswith("Wire_PTH") else "no LCSC code in hand list")
        if g["value"] == "SW_PWR":
            notes = ["KLS7-SS04-12F23-EG4, bought locally (not at LCSC); price unknown"]
        if code == R1K_CODE:
            notes = ["R33 (power switch); the same reel covers the optional R18/R19 rework; price unknown"]
        if code == "C125867":
            notes = ["AO4447A power switch P-FET; price unknown"]
        line = round(unit * order_qty, 4) if unit is not None else None
        rows.append({
            "LCSC": code, "Value": g["value"], "Package": pkg,
            "Qty_TA6586": qta, "Qty_DRV8874": qdrv, "Order_qty": order_qty,
            "Unit_USD": "" if unit is None else unit,
            "Line_USD": "" if line is None else line,
            "Refs_TA6586": " ".join(g["TA6586"]), "Refs_DRV8874": " ".join(g["DRV8874"]),
            "Note": "; ".join(notes), "_hand": True,
        })

    # Owner-choice lines taken from the old list (not in hand lists)
    drv8876 = old[DRV8876_CODE]
    rows.append({
        "LCSC": DRV8876_CODE, "Value": "DRV8876PWPR (stand-in for U6/U7)", "Package": drv8876["Package"],
        "Qty_TA6586": 0, "Qty_DRV8874": 0, "Order_qty": 0,  # owner 2026-12-24: build with DRV8874PWPR, DRV8876 is fallback only
        "Unit_USD": price_of(drv8876), "Line_USD": 0,
        "Refs_TA6586": "", "Refs_DRV8874": "",
        "Note": "FALLBACK ONLY, not ordered: owner builds with DRV8874PWPR (2026-12-24). Use only if DRV8874 cannot be bought; "
                "needs R18/R19 = 1.2k (see C22765). " + drv8876["Notes"].strip(), "_hand": False,
    })
    r1k = old[R1K_CODE] if R1K_CODE in old else None
    rows.append({
        "LCSC": R1K_CODE, "Value": "1.2k", "Package": "R_0603_1608Metric",
        "Qty_TA6586": 0, "Qty_DRV8874": 0, "Order_qty": 0,  # fallback only, with DRV8876
        "Unit_USD": "", "Line_USD": "",
        "Refs_TA6586": "", "Refs_DRV8874": "R18 R19",
        "Note": "R18/R19 rework to 1.2k (UNI-ROYAL 0603WAF1201T5E, Basic), only with DRV8876; ITRIP ~1.25 A; not a hand-list ref; price unknown. "
                + (r1k["Notes"].strip() if r1k else ""), "_hand": False,
    })
    rows.append({
        "LCSC": "C23162", "Value": "4.7k", "Package": "R_0603_1608Metric",
        "Qty_TA6586": 2, "Qty_DRV8874": 2, "Order_qty": PASSIVE_MOQ,
        "Unit_USD": "", "Line_USD": "",
        "Refs_TA6586": "R9 R10", "Refs_DRV8874": "R9 R10",
        "Note": "I2C pull-ups (UNI-ROYAL 0603WAF4701T5E), DNP on the board: fit only without the OLED; not a hand-list ref; price unknown", "_hand": False,
    })
    rows.append({
        "LCSC": "", "Value": "OLED socket stack, 11 mm", "Package": "2.54 mm female socket 1x4",
        "Qty_TA6586": 1, "Qty_DRV8874": 1, "Order_qty": 2 * BOARDS_COUNT + 1,
        "Unit_USD": "", "Line_USD": "",
        "Refs_TA6586": "DP0", "Refs_DRV8874": "DP0",
        "Note": "buy locally; OLED module underside at least 11 mm above the board (clears C11/C13); price unknown", "_hand": False,
    })
    return rows


def self_check(rows):
    for board in BOARDS:
        expected = Counter()
        for r in load_hand(board):
            expected[r["Designator"]] += 1
        got = Counter()
        for row in rows:
            if row["_hand"]:
                got.update(row[f"Refs_{board}"].split())
        missing = sorted(set(expected) - set(got))
        dup = sorted(ref for ref, n in got.items() if n != 1)
        assert not missing, f"{board}: refs missing from output: {missing}"
        assert not dup, f"{board}: refs not exactly once: {dup}"
        assert set(got) == set(expected), f"{board}: unexpected refs {sorted(set(got) - set(expected))}"
    return True


def main():
    rows = build()
    self_check(rows)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=OUT_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    known = [r for r in rows if r["Line_USD"] != ""]
    total = round(sum(r["Line_USD"] for r in known), 2)
    unknown = [r for r in rows if r["Line_USD"] == "" and r["Order_qty"] != 0]
    print(f"rows: {len(rows)}")
    print(f"total known-price lines: {total} USD ({len(known)} rows)")
    print(f"rows with unknown price: {len(unknown)}")
    print("self-check: OK (every hand-list ref exactly once per board)")
    print(f"wrote {OUT_CSV}")

    lines = [
        "# Rev 2.2 purchase: owner hand-solder parts (2 x TA6586 + 2 x DRV8874)", "",
        f"Generated by `make_purchase_rev22.py` from the hand-solder and DNP lists. Source prices: old Rev 2.1 list (same LCSC code only), seen 2026-12-22, USD.", "",
        f"- Rows: {len(rows)}",
        f"- Known-price total (excl. VAT, shipping, fees): **{total} USD** over {len(known)} rows",
        f"- Rows with unknown price: {len(unknown)} (wire pads excluded)", "",
        "**Buy elsewhere:** the TA6586 driver (C128851, stock 0 at LCSC) and **DRV8874PWPR, 5-6 pcs** (C1855818, owner buys from any official distributor; R18/R19 stay factory 2.2k). "
        "Their price is not in the total. See `DRV8874_sourcing.md` and `purchase_summary.md`. "
        "DRV8876PWPR + R18/R19 1.2k is a fallback only and is not ordered.", "",
        "Passives (0603/0805/1206) are ordered in 100-pc steps. Other parts: 2 per board type x 2 boards + 1 spare. "
        "Unit prices are the old list's price at its own quantity break; lines are recomputed at Order_qty.", "",
        "Rows with unknown price are listed in the CSV with a note. Hints in the notes point to codes that the old list priced, but those prices are not used.", "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
