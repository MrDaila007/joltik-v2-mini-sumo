# Copy the fresh exports into the shipped folders and zip them. Run from PCB/fab. Old files go to Trash, never deleted.
import pathlib,shutil,subprocess,zipfile
H=pathlib.Path(".")
def trash(p):
    if p.exists(): subprocess.run(["gio","trash","--",str(p)],check=True)
def pack(src,name,loose,zips):
    files=sorted(f for f in (H/".work"/src/"out").iterdir() if f.suffix!=".log"); assert len(files)==17,(src,len(files))
    for d in loose:
        trash(d); d.mkdir(parents=True)
        for f in files: shutil.copy(f,d)
    inzip=[f for f in files if f.suffix!=".pdf"]; assert len(inzip)==15
    for z in zips:
        trash(z)
        with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as a:
            for f in inzip: a.write(f,f.name)
pack("panel7","panel",[H/"gerber_panel"],[H/"MiniSumo_panel_gerber_drill.zip",H/"quote/MiniSumo_panel_gerber_drill.zip"])
for B in ("TA6586","DRV8874"):
    q=H/"quote_split"/B
    pack(f"split_{B}",B,[H/f"gerber_{B}",q/"gerber_drill"],[H/f"MiniSumo_{B}_gerber_drill.zip",q/f"MiniSumo_{B}_gerber_drill.zip"])
for f in (H/"assembly").glob("panel_*.csv"):
    if (H/"quote"/f.name).exists(): shutil.copy(f,H/"quote"/f.name)
