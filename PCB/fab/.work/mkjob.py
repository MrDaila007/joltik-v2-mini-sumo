# usage: mkjob.py board.kicad_pcb outdir prefix -- writes <prefix>-job.gbrjob using the real (renamed) file names found in outdir by extension
import pcbnew, sys, glob, os
b = pcbnew.LoadBoard(sys.argv[1]); out, pre = sys.argv[2], sys.argv[3]
w = pcbnew.GERBER_JOBFILE_WRITER(b)
for lid, ext in [(pcbnew.F_Cu,"gtl"),(pcbnew.In1_Cu,"g1"),(pcbnew.In2_Cu,"g2"),(pcbnew.B_Cu,"gbl"),(pcbnew.F_Paste,"gtp"),(pcbnew.B_Paste,"gbp"),
                 (pcbnew.F_SilkS,"gto"),(pcbnew.B_SilkS,"gbo"),(pcbnew.F_Mask,"gts"),(pcbnew.B_Mask,"gbs"),(pcbnew.Edge_Cuts,"gm1")]:
    f = glob.glob(f"{out}/{pre}-*.{ext}"); assert len(f) == 1, (ext, f)
    w.AddGbrFile(lid, os.path.basename(f[0]))
print(w.CreateJobFile(f"{out}/{pre}-job.gbrjob"))
