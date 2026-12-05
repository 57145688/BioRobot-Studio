"""BR-002 V0.2: three open-root tapered cavities in verified passive geometry.
Geometry candidate only: no pressure rating, seals, tubing, controls or predicted bending.
"""
from pathlib import Path
import json,math,sys
from build123d import Cone,Pos,Align,import_step
HERE=Path(__file__).resolve().parent
CORE=HERE.parents[2]/"BioSoft-Core"
sys.path.insert(0,str(CORE))
from biosoft_geometry import export_model

def bend_preview(length,angle_deg,segments=60):
    angle=math.radians(angle_deg)
    if not 0<=angle<=math.pi or segments<2:raise ValueError("invalid imposed bend")
    points=[]
    for i in range(segments+1):
        s=length*i/segments
        if angle==0:x,z=0,s
        else:
            k=angle/length
            x,z=(1-math.cos(k*s))/k,math.sin(k*s)/k
        points.append([x,0,z])
    return {"imposed_bend_deg":angle_deg,"arc_length_mm":length,"centerline_mm":points}

def generate(p,q,output=None):
    output=Path(output) if output is not None else HERE/"outputs"
    L,R,r=(p[k] for k in ("length_mm","base_radius_mm","tip_radius_mm"))
    off,a,b,h=(q[k] for k in ("center_offset_mm","inlet_radius_mm","distal_radius_mm","depth_mm"))
    w,lig=(q[k] for k in ("minimum_nominal_outer_wall_mm","minimum_nominal_inter_chamber_wall_mm"))
    orientation=q["orientation_deg"]
    if q["chamber_count"]!=3 or not all(math.isfinite(v) and v>0 for v in (L,R,r,off,a,b,h,w,lig)) or not math.isfinite(orientation) or not 0<b<=a or not h<L-5:raise ValueError("invalid cavity parameters")
    wall=min(R-off-a,R+(r-R)*h/L-off-b)
    separation=math.sqrt(3)*off-2*a
    if wall<w or separation<lig:raise ValueError("nominal geometric ligament too small")
    source=output/"octopus_arm.step"
    original=import_step(str(source))
    body=original
    out=output/"v02";out.mkdir(parents=True,exist_ok=True)
    align=(Align.CENTER,Align.CENTER,Align.MIN)
    chambers=[]
    removed=0.
    for i in range(3):
        theta=math.radians(orientation+120*i)
        x,y=off*math.cos(theta),off*math.sin(theta)
        core=Pos(x,y,0)*Cone(a,b,h,align=align)
        tool=Pos(x,y,-1)*Cone(a+(a-b)/h,b,h+1,align=align)
        expected=math.pi*h*(a*a+a*b+b*b)/3
        before=float(body.volume)
        body=body-tool
        actual=before-float(body.volume)
        if not math.isclose(actual,expected,rel_tol=1e-6,abs_tol=.001):
            raise ValueError(f"unexpected cavity removal {i}: {actual} vs {expected}")
        removed+=actual
        export_model(core,out,f"chamber_core_{i+1}")
        chambers.append({"id":f"C{i+1}","axis_xy_mm":[x,y],"nominal_volume_mm3":expected,"actual_removed_mm3":actual,"depth_mm":h})
    if len(body.solids())!=1:raise ValueError("body disconnected")
    report=export_model(body,out,"octopus_three_chamber")
    result={"case":"BR-002-V0.2","scope":"geometry only; open-root cavities, no pressure or actuation validation","parameters":q,"nominal_radial_outer_wall_mm":wall,"nominal_inter_chamber_ligament_mm":separation,"distal_solid_length_mm":L-h,"removed_volume_mm3":removed,"chambers":chambers,"geometry":report,"bend_preview":{"scope":"imposed constant-curvature kinematics of full centerline, not a load-deformation prediction","cases":[bend_preview(L,x) for x in q["preview_bend_deg"]]}}
    (out/"actuation_design.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("nominal_radial_outer_wall_mm","nominal_inter_chamber_ligament_mm","distal_solid_length_mm","removed_volume_mm3")},indent=2))
    print("BR-002 V0.2 THREE CHAMBER GEOMETRY PASS")

if __name__=="__main__":
    generate(*(json.loads((HERE/name).read_text(encoding="utf-8")) for name in ("parameters.json","actuation_parameters.json")))
