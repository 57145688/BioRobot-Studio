"""Independent STEP reimport and cavity volume reconciliation."""
import json,math
from pathlib import Path
from build123d import import_step
HERE=Path(__file__).resolve().parent/"outputs"
def main(output=None):
    root=Path(output) if output is not None else HERE
    original=import_step(str(root/"octopus_arm.step"))
    body=import_step(str(root/"v02/octopus_three_chamber.step"))
    report=json.loads((root/"v02/actuation_design.json").read_text(encoding="utf-8"))
    total=0.
    for i,c in enumerate(report["chambers"],1):
        core=import_step(str(root/f"v02/chamber_core_{i}.step"))
        assert len(core.solids())==1
        assert math.isclose(float(core.volume),c["nominal_volume_mm3"],rel_tol=1e-6)
        total+=float(core.volume)
    assert len(body.solids())==1
    assert math.isclose(float(original.volume)-float(body.volume),total,rel_tol=1e-6)
    assert report["geometry"]["status"]=="PASS"
    print("BR-002 V0.2 STEP REIMPORT PASS",float(body.volume),total)
if __name__=="__main__":main()
