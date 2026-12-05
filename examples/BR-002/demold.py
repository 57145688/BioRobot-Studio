"""Compare planar split directions of the verified passive BR-002 exterior."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"BioSoft-Core"))
from biosoft_demold import screen_verified
def main():
    import datetime
    source=HERE/"outputs/octopus_arm.stl"
    out=HERE/"outputs"/"demold"/datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    results=[]
    for axis in ("x","y"):
        for pitch in (1.,.5):
            r=screen_verified(source,out/f"{axis}_{pitch:g}",axis=axis,pitch_mm=pitch)
            results.append({k:v for k,v in r.items() if k!="blocked_samples"})
    summary={"scope":"sampled rigid planar split screen only; flexible release and production remain HOLD; existing A/B mold unchanged","candidates":results}
    (out/"comparison.json").write_text(json.dumps(summary,indent=2))
    print("BR-002 DEMOLD SCREEN COMPLETE",json.dumps(summary))
if __name__=="__main__":main()
