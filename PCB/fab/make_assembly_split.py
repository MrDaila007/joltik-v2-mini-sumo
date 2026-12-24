#!/usr/bin/env python3
"""Per-board (scenario B, no panel) JLCPCB BOM/CPL/hand/DNP lists. Same rules as make_assembly.py (kept in sync by hand: LCSC override, hold list,
JLC rotation offsets, bottom formula) but with the board's OWN designators. usage (from PCB/fab): make_assembly_split.py TA6586|DRV8874
Inputs: .work/split_<B>/fp.json (.work/dump.py), .work/split_<B>/pos_raw.csv (kicad-cli export pos --use-drill-file-origin, work copy with origin at board lower-left)
Output dir: quote_split/<B>/"""
import csv, json, re, collections, pathlib, sys
def merge_lcsc(rows):
    # JLCPCB flags "multiple BOM lines matched to the same part" (KEY0/START share C49234124): one line per (footprint, LCSC code)
    m = collections.OrderedDict()
    for c, d, f, l in rows:
        if l and (f, l) in m: m[(f, l)][1] += "," + d
        else: m[(f, l or d)] = [c, d, f, l]
    return [["TS-1187A tact switch" if c == "KEY0" else c, *rest] for c, *rest in m.values()]
H = pathlib.Path(__file__).parent
B = sys.argv[1]; assert B in ("TA6586", "DRV8874")
fps = json.load(open(H/f".work/split_{B}/fp.json")); pos = {p["Ref"]: p for p in csv.DictReader(open(H/f".work/split_{B}/pos_raw.csv"))}
OUT = H/"quote_split"/B/"assembly"; OUT.mkdir(parents=True, exist_ok=True)
SKIP = re.compile(r"^(TP\d+|JP\d+|REF\*\*|KiKit_TO_\d+|KiKit_MB_.*|Hole_.*)$")
DRV_NOTE = "R18/R19 are factory-placed 2.2k (DRV8874); if DRV8876 is fitted here, rework them to 1.2k (C22765)"
WIRE = re.compile(r"^Wire_PTH_")
# picks file is keyed by PANEL designators (DRV8874 = +100 on the number)
def panel_uid(ref): return re.sub(r"\d+", lambda m: str(int(m.group()) + 100), ref, 1) if B == "DRV8874" else ref
picks = {d.strip(): r["lcsc"] for r in csv.DictReader(open(H/"assembly/lcsc_picks.csv")) for d in r["designators"].split(",") if r["lcsc"].startswith("C")}
ext = {d.strip(): r["basic_or_extended"] for r in csv.DictReader(open(H/"assembly/lcsc_picks.csv")) for d in r["designators"].split(",")}
rows = []
for f in fps:
    if SKIP.match(f["ref"]): continue
    p = f["props"]; r = dict(ref=f["ref"], val=f["val"], pkg=f["fp"], mpn=p.get("MPN", ""), mfr=p.get("Manufacturer", ""), lcsc=p.get("LCSC", ""),
        cls="DNP" if f["dnp"] else ("SMD" if f["smd"] else "HAND"), side=f["side"])
    if not r["lcsc"]: r["lcsc"] = picks.get(panel_uid(r["ref"]), "")
    r["type"] = ext.get(panel_uid(r["ref"]), "unknown")
    if r["cls"] == "SMD" and (p.get("Assembly") == "HAND" or r["side"] == "B"): r["cls"] = "HAND"; r["hold"] = True  # factory places top SMD only
    rows.append(r)
key = lambda r: (re.sub(r"\d+.*", "", r["ref"]), int((re.search(r"\d+", r["ref"]) or [0])[0]) if re.search(r"\d+", r["ref"]) else 0, r["ref"])
rows.sort(key=key)
smd = [r for r in rows if r["cls"] == "SMD"]; hand = [r for r in rows if r["cls"] == "HAND"]; dnp = [r for r in rows if r["cls"] == "DNP"]
def write(name, header, data):
    with open(OUT/name, "w", newline="") as fh: w = csv.writer(fh); w.writerow(header); w.writerows(data)
g = collections.OrderedDict()
for r in smd: g.setdefault((r["val"], r["pkg"], r["lcsc"]), []).append(r["ref"])
write(f"{B}_JLCPCB_BOM_SMD.csv", ["Comment", "Designator", "Footprint", "LCSC Part #"], merge_lcsc([[k[0], ",".join(v), k[1], k[2]] for k, v in g.items()]))
# TSOT-23 270, not KiBot 180: JLCPCB preview 2026-12-22 showed the C2071056 (U18) model 90 deg off at 180; see assembly/CPL_rotation_audit.md
JLC_OFFSETS = [(r"^SOT-23", 180), (r"^TSOT-23", 270), (r"^TSSOP-", 270), (r"^HTSSOP-", 270), (r"^VSSOP-10_", 270)]  # CP_Elec: no offset (audit correction 2026-12-22)
fpn = {r["ref"]: r["pkg"] for r in smd}
cpl = []
for r in smd:
    p = pos[r["ref"]]; bot = p["Side"] == "bottom"; rot = float(p["Rot"])
    off = next((a for rx, a in JLC_OFFSETS if re.search(rx, r["pkg"])), 0)
    out = ((180 - rot if bot else rot) + off) % 360
    cpl.append([r["ref"], f'{float(p["PosX"]):.4f}mm', f'{float(p["PosY"]):.4f}mm', "Bottom" if bot else "Top", f"{out:g}"])
write(f"{B}_JLCPCB_CPL_SMD.csv", ["Designator", "Mid X", "Mid Y", "Layer", "Rotation"], cpl)
write(f"{B}_handsolder_THT.csv", ["Designator", "Value", "Footprint", "MPN", "LCSC", "Side", "Note"],
      [[r["ref"], r["val"], r["pkg"], r["mpn"], r["lcsc"], r["side"], ("SMD: owner hand-solders (bottom side or Assembly=HAND)" if r.get("hold") else "wire pads, owner solders wire/connector" if WIRE.match(r["pkg"]) else "module/connector/header: owner hand-solders") + ("; " + DRV_NOTE if r["val"] == "DRV8874PWPR" else "")] for r in hand])
write(f"{B}_DNP.csv", ["Designator", "Value", "Footprint", "MPN", "LCSC", "Side"], [[r["ref"], r["val"], r["pkg"], r["mpn"], r["lcsc"], r["side"]] for r in dnp])
write(f"{B}_BOM_full.csv", ["Designator", "Class", "Value", "Footprint", "MPN", "Manufacturer", "LCSC", "Side"], [[r["ref"], r["cls"], r["val"], r["pkg"], r["mpn"], r["mfr"], r["lcsc"], r["side"]] for r in rows])
nolcsc = [r["ref"] for r in smd if not r["lcsc"]]
assert not nolcsc, nolcsc
assert len(cpl) == len(smd) and all(float(c[1][:-2]) > -1 and float(c[2][:-2]) > -1 and float(c[1][:-2]) < 81 and float(c[2][:-2]) < 39 for c in cpl), "CPL outside board box"
# Extended count per BOM line: known only where lcsc_picks.csv has the type
lt = collections.Counter(); 
for k, v in g.items(): lt[ext_t := collections.Counter(next(r["type"] for r in smd if r["ref"] == x) for x in v).most_common(1)[0][0]] += 1
print(f"{B}: SMD {len(smd)} (top {sum(c[3]=='Top' for c in cpl)} / bottom {sum(c[3]=='Bottom' for c in cpl)}), BOM lines {len(g)}, hand {len(hand)}, DNP {len(dnp)} {[r['ref'] for r in dnp]}; line types {dict(lt)}")
