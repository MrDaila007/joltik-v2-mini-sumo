#!/usr/bin/env python3
"""Build panel BOM/CPL sets from footprint dump (.work/panel_fp.json) + kicad-cli pos CSV (.work/panel_pos_raw.csv).
Run from PCB/fab:  python3 make_assembly.py   (see README for the two inputs)."""
import csv, json, re, collections, pathlib
H = pathlib.Path(__file__).parent
fps = json.load(open(H/".work/panel_fp.json"))
pos = list(csv.DictReader(open(H/".work/panel_pos_raw.csv")))
SKIP = re.compile(r"^(TP\d+|JP\d+|REF\*\*|KiKit_TO_\d+|KiKit_MB_.*|Hole_.*)$")  # no part is placed: pads, holes, fiducials
def uid(f, seen):
    return f["ref"]  # panelize.py now makes every ref unique (DRV8874: +100 or _2 suffix)
seen = collections.defaultdict(list)
for f in fps: seen[f["ref"]].append(f)
rows = []
for f in fps:
    if SKIP.match(f["ref"]): continue
    p = f["props"]
    cls = "DNP" if f["dnp"] else ("SMD" if f["smd"] else "HAND")
    rows.append(dict(uid=uid(f, seen), ref=f["ref"], val=f["val"], pkg=f["fp"], mpn=p.get("MPN", ""), mfr=p.get("Manufacturer", ""),
                     lcsc=p.get("LCSC", ""), desc=p.get("Description", ""), cls=cls, smd=f["smd"], side=f["side"],
                     x=f["x"], y=f["y"], rot=f["rot"]))
# LCSC numbers picked in assembly/lcsc_picks.csv (owner-approved), applied only where the board has none.
picks = {d.strip(): r["lcsc"] for r in csv.DictReader(open(H/"assembly/lcsc_picks.csv")) for d in r["designators"].split(",") if r["lcsc"].startswith("C")}
for r in rows:
    if not r["lcsc"]: r["lcsc"] = picks.get(r["uid"], "")
rows.sort(key=lambda r: (re.sub(r"\d+.*", "", r["ref"]), int((re.search(r"\d+", r["ref"]) or [0])[0]) if re.search(r"\d+", r["ref"]) else 0, r["uid"]))
# Rev 2.2 owner decisions 2026-12-22: the factory places top SMD only. Bottom-side parts and top parts with the field Assembly=HAND
# (470 uF cans, DRV8874 U6/U7) are hand-soldered: listed in the hand file, not in BOM/CPL.
assembly = {f["ref"]: f["props"].get("Assembly", "") for f in fps}
DRV_NOTE = "R18/R19 are factory-placed 2.2k (DRV8874); if DRV8876 is fitted here, rework them to 1.2k (C22765)"
WIRE = re.compile(r"^Wire_PTH_")  # M1/M2/M101/M102 motor wire pads: hand-soldered, no LCSC part, not in factory BOM/CPL
for r in rows:
    if r["cls"] == "SMD" and (assembly[r["ref"]] == "HAND" or r["side"] == "B"): r["cls"] = "HAND"; r["hold"] = True
smd = [r for r in rows if r["cls"] == "SMD"]
hand = [r for r in rows if r["cls"] == "HAND"]
dnp = [r for r in rows if r["cls"] == "DNP"]
def write(name, header, data):
    with open(H/"assembly"/name, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(data)
def merge_lcsc(rows):
    # JLCPCB flags "multiple BOM lines matched to the same part" (KEY0/START share C49234124): one line per (footprint, LCSC code)
    m = collections.OrderedDict()
    for c, d, f, l in rows:
        if l and (f, l) in m: m[(f, l)][1] += "," + d
        else: m[(f, l or d)] = [c, d, f, l]
    return [["TS-1187A tact switch" if c == "KEY0" else c, *rest] for c, *rest in m.values()]
def group(rs):
    g = collections.OrderedDict()
    for r in rs: g.setdefault((r["val"], r["pkg"], r["mpn"], r["lcsc"]), []).append(r["uid"])
    return g
smd = [r for r in rows if r["cls"] == "SMD"]
hand = [r for r in rows if r["cls"] == "HAND"]
dnp = [r for r in rows if r["cls"] == "DNP"]
g = group(smd)
write("panel_JLCPCB_BOM_SMD.csv", ["Comment", "Designator", "Footprint", "LCSC Part #"],
      merge_lcsc([[k[0], ",".join(v), k[1], k[3]] for k, v in g.items()]))
write("panel_PCBWay_BOM_SMD.csv", ["Line#", "Qty", "Designator", "MPN", "Manufacturer", "Description", "Package", "Type"],
      [[i, len(v), ",".join(v), k[2], next(r["mfr"] for r in smd if r["uid"] == v[0]), f"{k[0]} (LCSC {k[3]})" if k[3] else k[0], k[1], "SMD"]
       for i, (k, v) in enumerate(g.items(), 1)])
write("panel_Elecrow_BOM_SMD.csv", ["Item", "Designator", "Qty", "Value", "Footprint", "Manufacturer", "MPN", "LCSC"],
      [[i, ",".join(v), len(v), k[0], k[1], next(r["mfr"] for r in smd if r["uid"] == v[0]), k[2], k[3]] for i, (k, v) in enumerate(g.items(), 1)])
pm = {(p["Ref"]): p for p in pos}
cpl = []
for r in smd:
    p = pm.get(r["ref"])
    assert p, r["ref"]
    cpl.append([r["uid"], f'{float(p["PosX"]):.4f}mm', f'{float(p["PosY"]):.4f}mm', "Top" if p["Side"] == "top" else "Bottom", f'{float(p["Rot"]) % 360:g}'])
# Rotation offset table (first match wins; regex on KiCad footprint name; degrees added in the fabricator frame).
# Sources: KiBot DEFAULT_ROTATIONS (derived from JLCKicadTools DB), https://github.com/INTI-CMNB/KiBot/blob/master/kibot/misc.py ;
# KiBot JLCPCB template: mirror_bottom=true, negative_bottom=false, https://kibot.readthedocs.io/en/master/notes_position.html ;
# project skill jlcpcb/SKILL.md "Rotation Offsets" (SOT-23* +180). Details and confidence: assembly/CPL_rotation_audit.md
# TSOT-23 270, not KiBot 180: JLCPCB preview 2026-12-22 showed the C2071056 (U18) model 90 deg off at 180; see assembly/CPL_rotation_audit.md
JLC_OFFSETS = [(r"^SOT-23", 180), (r"^TSOT-23", 270), (r"^TSSOP-", 270), (r"^HTSSOP-", 270), (r"^VSSOP-10_", 270)]  # CP_Elec_ removed 2026-12-22: the JLCPCB preview of C3445246 showed the negative stripe on our + pad with KiBot +180, so no offset; re-check in the preview
# Oriented families with NO published rule: left raw (offset 0) and flagged in the audit. shortcut: no JLC rule known, check placement preview.
UNKNOWN = re.compile(r"^(D_SMB|SW_SMD_|SW_Push_|L_APV_)")
# Per fabricator: (offset table, bottom handling). JLCPCB bottom: rot = 180 - kicad_rot + offset (KiBot mirror_bottom). PCBWay/Elecrow: no published convention found -> raw.
PROFILES = {"JLCPCB": (JLC_OFFSETS, True), "PCBWay": ([], False), "Elecrow": ([], False)}
fpname = {r["uid"]: r["pkg"] for r in smd}
def corrected(uid, layer, rot, table, mirror):
    off = next((a for rx, a in table if re.search(rx, fpname[uid])), 0)
    return (((180 - rot) if (mirror and layer == "Bottom") else rot) + off) % 360
hdr = ["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]
write("panel_KiCad_raw_CPL_SMD.csv", hdr, cpl)
for n, (table, mirror) in PROFILES.items():
    write(f"panel_{n}_CPL_SMD.csv", hdr, [c[:4] + [f"{corrected(c[0], c[3], float(c[4]), table, mirror):g}"] for c in cpl])
flag = sorted({r["pkg"] for r in smd if UNKNOWN.match(r["pkg"])})
print("oriented families without a published rule (raw):", flag)
write("panel_handsolder_THT.csv", ["Designator", "Value", "Footprint", "MPN", "LCSC", "Side", "Board", "Note"],
      [[r["uid"], r["val"], r["pkg"], r["mpn"], r["lcsc"], r["side"], "TA6586" if r["y"] < 39.05 else "DRV8874", ("SMD: owner hand-solders (bottom side or Assembly=HAND)" if r.get("hold") else "wire pads, owner solders wire/connector" if WIRE.match(r["pkg"]) else "module/connector/header: owner hand-solders") + ("; " + DRV_NOTE if r["val"] == "DRV8874PWPR" else "")] for r in hand])
write("panel_DNP.csv", ["Designator", "Value", "Footprint", "MPN", "LCSC", "Side"], [[r["uid"], r["val"], r["pkg"], r["mpn"], r["lcsc"], r["side"]] for r in dnp])
write("panel_BOM_full.csv", ["Designator", "Class", "Value", "Footprint", "MPN", "Manufacturer", "LCSC", "Side"],
      [[r["uid"], r["cls"], r["val"], r["pkg"], r["mpn"], r["mfr"], r["lcsc"], r["side"]] for r in rows])
miss = [r for r in smd + hand if not r["lcsc"] and not WIRE.match(r["pkg"])]
write("panel_missing_LCSC.csv", ["Designator", "Class", "Value", "Footprint", "MPN"], [[r["uid"], r["cls"], r["val"], r["pkg"], r["mpn"]] for r in miss])
print(f"SMD parts {len(smd)} in {len(g)} lines; HAND {len(hand)}; DNP {len(dnp)}; missing LCSC {len(miss)} ({sum(1 for r in smd if not r['lcsc'])} SMD); CPL rows {len(cpl)}; bottom {sum(1 for c in cpl if c[3]=='Bottom')}")
