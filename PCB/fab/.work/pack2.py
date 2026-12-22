# quote_split/*_quote.zip and the Rev 2.2 quote package. Run from PCB/fab after pack.py.
import pathlib,subprocess,zipfile
H=pathlib.Path(".")
def make(z,root,names):
    names=list(names); assert all((root/n).is_file() for n in names),names
    if z.exists(): subprocess.run(["gio","trash","--",str(z)],check=True)
    with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as a:
        for n in names: a.write(root/n,n)
    print(z,len(names))
for B in ("TA6586","DRV8874"):
    r=H/"quote_split"/B
    make(H/f"quote_split/MiniSumo_{B}_quote.zip",r,[f"MiniSumo_{B}_gerber_drill.zip","README.md"]+sorted(str(p.relative_to(r)) for d in ("assembly","gerber_drill") for p in (r/d).iterdir()))
z=H/"MiniSumo_Rev22_quote_package.zip"
make(z,H,zipfile.ZipFile(z).namelist())
