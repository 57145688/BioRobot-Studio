"""BR-002 passive biomimetic octopus arm geometry, no pressure rating."""
from pathlib import Path
import math,sys,json
from build123d import Cone, Pos, Plane, Align, Axis, GeomType, fillet
HERE=Path(__file__).resolve().parent
CORE=HERE.parents[2]/"BioSoft-Core"
sys.path.insert(0,str(CORE))
from biosoft_geometry import export_model

def generate(p,output=None):
    output=Path(output) if output is not None else HERE/"outputs"
    L=p["length_mm"]; R=p["base_radius_mm"]; r=p["tip_radius_mm"]
    n=p["sucker_pairs"]; a=p["row_angle_deg"]
    start=p["first_pair_z_mm"]; end=p["last_pair_z_mm"]
    rb=p["sucker_radius_base_mm"]; rt=p["sucker_radius_tip_mm"]
    hb=p["sucker_height_base_mm"]; ht=p["sucker_height_tip_mm"]
    if not all(math.isfinite(v) and v>0 for v in (L,R,r,a,start,end,rb,rt,hb,ht)) or not (0<r<R<L and 0<start<end<L-r and 15<=a<=65 and 2<=n<=30 and type(n) is int and rt<=rb and ht<=hb):
        raise ValueError("invalid dimensions")
    if (end-start)/(n-1)<=2*rb:raise ValueError("axial cup overlap")
    H=L
    align=(Align.CENTER,Align.CENTER,Align.MIN)
    arm=Cone(R,r,H,align=align)
    top=arm.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1:]
    arm=fillet(top,radius=min(1.0,r/3))
    body_report=export_model(arm,output,"arm_blank")
    cups=[]
    for i in range(n):
        u=i/(n-1); z=start+(end-start)*u; radius=R+(r-R)*z/H
        cr=rb+(rt-rb)*u; ch=hb+(ht-hb)*u
        if 2*radius*math.sin(math.radians(a))<=2*cr:
            raise ValueError("paired cup spacing too small")
        local=Cone(cr*.73,cr,ch,align=align)-Pos(0,0,ch*.36)*Cone(cr*.32,cr*.81,ch*.64+.12,align=align)
        for sign in (-1,1):
            theta=math.radians(sign*a); nx=math.sin(theta); ny=-math.cos(theta)
            origin=((radius-.8)*nx,(radius-.8)*ny,z)
            cup=Plane(origin=origin,x_dir=(0,0,1),z_dir=(nx,ny,0)).location*local
            arm=arm+cup
            cups.append({"pair":i+1,"row":sign,"center_mm":list(origin),"rim_diameter_mm":2*cr,"height_mm":ch})
    if len(arm.solids())!=1:raise ValueError("arm and suction cups are not a single connected solid")
    report=export_model(arm,output,"octopus_arm")
    design={"case":"BR-002","scope":"passive geometry only; no actual suction, actuation or material qualification","parameters":p,"sucker_count":len(cups),"suckers":cups,"body_report":body_report,"assembly_report":report}
    (output/"design.json").write_text(json.dumps(design,indent=2),encoding="utf-8")
    print(json.dumps({"case":"BR-002","sucker_count":len(cups),"volume_mm3":report["brep_volume_mm3"],"mesh_relative_error":report["mesh_relative_error"],"solid_count":report["solid_count"]},indent=2))
    print("BR-002 GEOMETRY PASS")
if __name__=="__main__":generate(json.loads((HERE/"parameters.json").read_text(encoding="utf-8")))
