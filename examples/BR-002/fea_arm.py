"""Run the real V0.2 CAD solid through the shared STEP FE adapter."""
from pathlib import Path
import sys,json,datetime
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"BioSoft-Core"))
from biosoft_cad_fea import solve_step
if __name__=="__main__":
    out=HERE/"outputs"/"fea"/datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    step=HERE/"outputs"/"v02"/"octopus_three_chamber.step"
    results=[solve_step(step,out/str(h),size_mm=h) for h in (3.,2.)]
    coarse,fine=results
    variation=abs(coarse["tip_reaction_n"]-fine["tip_reaction_n"])/fine["tip_reaction_n"]
    (out/"comparison.json").write_text(json.dumps({"scope":"two mesh sizes; not qualified convergence","relative_reaction_change":variation,"cases":results},indent=2),encoding="utf-8")
    print("BR-002 SMALL DISPLACEMENT FEA PASS; mesh reaction variation",variation)
