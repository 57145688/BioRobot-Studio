from pathlib import Path
import sys, json, math
from build123d import Cylinder, Pos, Align
here = Path(__file__).resolve().parent
core = here.parents[2] / "BioSoft-Core"
sys.path.insert(0, str(core))
from biosoft_geometry import export_model

p = json.loads((here / "parameters.json").read_text(encoding="utf-8"))
n = p["petals"]
r = p["petal_radius_mm"]
h = p["hub_radius_mm"]
d = p["petal_center_mm"]
t = p["thickness_mm"]
if type(n) is not int or not 3 <= n <= 12 or not all(math.isfinite(x) and x > 0 for x in (r,h,d,t)) or d >= h+r:
    raise ValueError("invalid flower parameters")
align = (Align.CENTER, Align.CENTER, Align.MIN)
body = Cylinder(h,t,align=align)
for i in range(n):
    a = 2*math.pi*i/n
    body = body + Pos(d*math.cos(a),d*math.sin(a),0)*Cylinder(r,t,align=align)
if len(body.solids()) != 1:
    raise ValueError("flower must be one connected solid")
print(json.dumps(export_model(body, here / "outputs", "flower"), indent=2))
print("BR-001 GEOMETRY PASS")
