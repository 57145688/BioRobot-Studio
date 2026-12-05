"""Generate a true parametric mesh skeleton preview and separate CAD link candidates."""
import argparse,json,sys,math
from pathlib import Path
from kinematics import pose
def main():
    parser=argparse.ArgumentParser()
    here=Path(__file__).resolve().parent
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--height-mm",type=float,default=None)
    a=parser.parse_args()
    p=json.loads((here/"parameters.json").read_text())
    h=p["hip_height_mm"] if a.height_mm is None else a.height_mm
    stand=pose(p,h)
    crouch=pose(p,h*.7)
    motion=[pose(p,h,20,2*math.pi*k/24) for k in range(24)]
    import numpy as np
    import trimesh
    from build123d import Cylinder,Align
    sys.path.insert(0,str(here.parents[2]/"BioSoft-Core"))
    from biosoft_geometry import export_model
    a.output.mkdir(parents=True,exist_ok=False)
    scene=trimesh.Scene()
    def rod(name,start,end,r,color):
        m=trimesh.creation.cylinder(radius=r,segment=np.array([start,end]),sections=24)
        m.visual.face_colors=color
        m.apply_scale(.001)
        scene.add_geometry(m,geom_name=name,node_name=name)
    def ball(name,center,r,color):
        m=trimesh.creation.icosphere(subdivisions=2,radius=r)
        m.apply_translation(center);m.apply_scale(.001)
        m.visual.face_colors=color
        scene.add_geometry(m,geom_name=name,node_name=name)
    half=p["body_length_mm"]/2
    rod("spine",[-half,0,h],[half,0,h],14,[100,140,190,255])
    for label,x in (("front",p["axle_mm"]/2),("rear",-p["axle_mm"]/2)):
        rod(label+"_crossbar",[x,-p["track_mm"]/2,h],[x,p["track_mm"]/2,h],10,[100,140,190,255])
    for name,leg in stand["legs"].items():
        for joint in ("hip","knee","foot"):
            ball(name+"_"+joint,leg[joint],11 if joint!="foot" else 13,[90,95,100,255])
        rod(name+"_upper",leg["hip"],leg["knee"],p["link_radius_mm"],[220,155,80,255])
        rod(name+"_lower",leg["knee"],leg["foot"],p["link_radius_mm"],[220,155,80,255])
    neck=[half+p["neck_length_mm"]*.7,0,h+p["neck_length_mm"]*.7]
    rod("neck",[half,0,h],neck,9,[100,140,190,255])
    rod("head",neck,[neck[0]+p["head_length_mm"],0,neck[2]],23,[100,140,190,255])
    last=[-half,0,h]
    for i in range(p["tail_segments"]):
        t=.25*(i+1)
        d=p["tail_length_mm"]/p["tail_segments"]
        nxt=[last[0]-d*math.cos(t),0,last[2]+d*math.sin(t)]
        rod("tail_"+str(i),last,nxt,6,[125,190,140,255])
        last=nxt
    (a.output/"skeleton.glb").write_bytes(scene.export(file_type="glb"))
    reports={}
    for group in ("front","rear"):
        for j,length in enumerate(p[group+"_links_mm"]):
            name=group+"_link_"+str(j)
            reports[name]=export_model(Cylinder(p["link_radius_mm"],length,align=(Align.CENTER,Align.CENTER,Align.MIN)),a.output,name)
    data={"scope":"preview geometry and unjointed link blanks only; no servo mounts or verified gait","stand":stand,"crouch":crouch,"motion":motion,"reports":reports}
    (a.output/"kinematics.json").write_text(json.dumps(data,indent=2,allow_nan=False),encoding="utf-8")
    print("BR-003 GEOMETRY CANDIDATE GENERATED")
if __name__=="__main__":main()
