#!/usr/bin/env python3
"""Self-check of the JLCPCB top-side sets against the footprint dumps. Run from PCB/fab after make_assembly*.py."""
import csv, json, pathlib, re
H = pathlib.Path(__file__).parent
# LCSC -> (footprint prefix, JLCPCB library type); source: docs/design-decisions/rev22-bom-consolidation.md (read 2026-12-22)
B, X = "Basic", "Extended"
PARTS = {"C14663": ("C_0603", B), "C28323": ("C_0805", B), "C1729": ("C_0805", B), "C13585": ("C_1206", B), "C12891": ("C_1206", B),
         "C54620127": ("L_APV", X), "C22775": ("R_0603", B), "C22859": ("R_0603", B), "C25804": ("R_0603", B), "C23153": ("R_0603", B),
         "C4190": ("R_0603", B), "C728306": ("R_2512", X), "C7394021": ("SOT-23-5", X), "C128416": ("SOT-23-5", X),
         "C318884": ("SW_Push", B), "C2071056": ("TSOT-23-6", X), "C90755": ("TSSOP-14", X), "C2864837": ("VSSOP-10", X)}
SKIP = re.compile(r"^(TP\d+|JP\d+|REF\*\*|KiKit_.*|Hole_.*)$")
def rd(p): return list(csv.DictReader(open(p)))
def check(name, dump, bom, cpl):
    fps = [f for f in json.load(open(dump)) if not SKIP.match(f["ref"])]
    want = {f["ref"] for f in fps if f["smd"] and f["side"] == "F" and not f["dnp"] and f["props"].get("Assembly") != "HAND"}
    lines, rows = rd(bom), rd(cpl)
    in_bom = [d for r in lines for d in r["Designator"].split(",")]
    in_cpl = [r["Designator"] for r in rows]
    assert len(set(in_bom)) == len(in_bom) and len(set(in_cpl)) == len(in_cpl), name + ": duplicate designator"
    assert set(in_bom) == set(in_cpl) == want, (name, set(in_bom) ^ want, set(in_cpl) ^ want)
    assert all(r["Layer"] == "Top" for r in rows), name
    fp = {f["ref"]: f["fp"] for f in fps}
    for r in lines:
        pre = PARTS[r["LCSC Part #"]][0]
        bad = [d for d in r["Designator"].split(",") if not fp[d].startswith(pre)]
        assert not bad, (name, r["LCSC Part #"], bad)
    codes = {r["LCSC Part #"] for r in lines}
    ext = sorted(c for c in codes if PARTS[c][1] == X)
    print(f"{name}: placed {len(want)}, BOM lines {len(lines)}, unique LCSC {len(codes)}: Basic {len(codes) - len(ext)}, Extended {len(ext)} {ext}")
    return {r["Designator"]: (r["Rotation"], fp[r["Designator"]]) for r in rows}
P = check("panel", H/".work/panel_fp.json", H/"assembly/panel_JLCPCB_BOM_SMD.csv", H/"assembly/panel_JLCPCB_CPL_SMD.csv")
n = 0
for board, k in (("TA6586", 0), ("DRV8874", 100)):
    a = H/"quote_split"/board/"assembly"
    S = check(board, H/f".work/split_{board}/fp.json", a/f"{board}_JLCPCB_BOM_SMD.csv", a/f"{board}_JLCPCB_CPL_SMD.csv")
    for ref, v in S.items():
        pref = re.sub(r"\d+", lambda m: str(int(m.group()) + k), ref, 1)
        assert P[pref] == v, (board, ref, P[pref], v); n += 1
    for ref, (rot, f) in sorted(S.items()):
        if f.startswith(("SOT", "TSOT", "TSSOP", "VSSOP", "SW_")): print(f"  {ref} {f.split('_')[0]} rot {rot}")
assert n == len(P)
print("OK: placed = top SMD - HAND - DNP; BOM == CPL designators; panel == boards")
