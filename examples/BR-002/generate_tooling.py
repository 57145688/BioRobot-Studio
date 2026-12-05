"""Split external negative geometry; demolding feasibility remains HOLD."""
from pathlib import Path
import sys,json,math
from build123d import Box,Align,Pos,import_step
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[2]/"BioSoft-Core"))
from biosoft_geometry import export_model
def main(output=None):
    output=Path(output) if output is not None else HERE/"outputs"
    source=import_step(str(output/"octopus_arm.step"))
    bb=source.bounding_box();border=5
    x=max(abs(bb.min.X),abs(bb.max.X))+border
    y0=bb.min.Y-border;y1=bb.max.Y+border
    z0=bb.min.Z-0.0;z1=bb.max.Z+border
    align=(Align.MIN,Align.MIN,Align.MIN)
    out=output/"v03";out.mkdir(parents=True,exist_ok=True)
    reports={};removed=0
    for name,x0 in (("mold_A",-x),("mold_B",0)):
        blank=Pos(x0,y0,z0)*Box(x,y1-y0,z1-z0,align=align)
        negative=blank-source
        if len(negative.solids())!=1:raise ValueError("disconnected mold")
        removed+=float(blank.volume)-float(negative.volume)
        reports[name]=export_model(negative,out,name)
        reimport=import_step(str(out/(name+".step")))
        assert math.isclose(float(reimport.volume),float(negative.volume),rel_tol=1e-6)
    assert math.isclose(removed,float(source.volume),rel_tol=1e-6)
    (out/"tooling_report.json").write_text(json.dumps({"status":"GEOMETRY_PASS","scope":"negative split geometry only; undercut/demolding, tolerances, runner/vents, registration and sealing HOLD","split_plane":"x=0","removed_volume_mm3":removed,"source_volume_mm3":float(source.volume),"parts":reports},indent=2),encoding="utf-8")
    print("BR-002 V0.3 TOOLING GEOMETRY PASS",removed)
if __name__=="__main__":main()
