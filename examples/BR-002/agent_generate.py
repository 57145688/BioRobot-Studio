"""Approved standalone BR-002 candidate; no changes to reference parameters or outputs."""
import json,sys
from pathlib import Path
import generate,generate_actuation,generate_tooling,verify_actuation
def main():
    spec=Path(sys.argv[1]);out=Path(sys.argv[2]);data=json.loads(spec.read_text(encoding="utf-8"))
    if out.exists():raise FileExistsError(out)
    p,q=data["arm"],data["chambers"]
    generate.generate(p,out)
    generate_actuation.generate(p,q,out)
    verify_actuation.main(out)
    generate_tooling.main(out)
    if data["fea"]:
        from biosoft_cad_fea import solve_step
        solve_step(out/"v02/octopus_three_chamber.step",out/"fea",size_mm=3.)
    a=json.loads((out/"v02/actuation_design.json").read_text())
    m=json.loads((out/"v03/tooling_report.json").read_text())
    report={"state":"GENERATED","scope":"research geometry; demolding, pressure performance, material and manufacturing qualification HOLD","suckers":2*p["sucker_pairs"],"solid_volume_mm3":a["geometry"]["brep_volume_mm3"],"nominal_wall_mm":a["nominal_radial_outer_wall_mm"],"nominal_ligament_mm":a["nominal_inter_chamber_ligament_mm"],"tooling":m["status"],"fea":json.loads((out/"fea/fea_report.json").read_text()) if data["fea"] else None}
    (out/"summary.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print("BR-002 APPROVED CANDIDATE GENERATED")
if __name__=="__main__":main()
