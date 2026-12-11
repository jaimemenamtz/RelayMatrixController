import pcbnew,sys
f='/home/claude/kicad_dpb/DPB_mux/DPB_mux.kicad_pcb'
b=pcbnew.LoadBoard(f)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(f,b)
pcbnew.WriteDRCReport(b,'/tmp/drc.rpt',pcbnew.EDA_UNITS_MILLIMETRES,True)
for r in ('J1','J2','J3'):
    fp=b.FindFootprintByReference(r); bb=fp.GetBoundingBox(False,False)
    print(r,[round(pcbnew.ToMM(v)-o,2) for v,o in ((bb.GetLeft(),50),(bb.GetTop(),50),(bb.GetRight(),50),(bb.GetBottom(),50))])
