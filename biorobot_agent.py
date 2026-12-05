"""Local BR-002 MCP with bounded parameter proposals and the existing Core approval gate."""
import sys,json,math,uuid,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CORE=ROOT.parent/"BioSoft-Core"
CASE=ROOT/"examples/BR-002"
sys.path.insert(0,str(CORE))
from biosoft_agent_jobs import JobStore,digest
from mcp.server.fastmcp import FastMCP
class RobotJobs(JobStore):
    def defaults(self):
        return {"arm":json.loads((CASE/"parameters.json").read_text()),"chambers":json.loads((CASE/"actuation_parameters.json").read_text()),"fea":False}
    def propose_arm(self,arm=None,chambers=None,fea=False):
        spec=self.defaults()
        for key,patch in (("arm",arm or {}),("chambers",chambers or {})):
            if not isinstance(patch,dict) or not set(patch)<=set(spec[key]):raise ValueError("unknown parameter")
            if "preview_bend_deg" in patch or "chamber_count" in patch or "minimum_nominal_outer_wall_mm" in patch or "minimum_nominal_inter_chamber_wall_mm" in patch:raise ValueError("fixed research checks cannot be changed")
            for k,v in patch.items():
                if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or abs(v)>360:raise ValueError("parameter outside research envelope")
            spec[key].update(patch)
        p,q=spec["arm"],spec["chambers"]
        L,R,r,n=p["length_mm"],p["base_radius_mm"],p["tip_radius_mm"],p["sucker_pairs"]
        if not 120<=L<=240 or not 12<=R<=22 or not 2<=r<=6 or type(n) is not int or not 2<=n<=16:raise ValueError("outside study envelope")
        if not 0<q["depth_mm"]<L-5 or not 0<q["distal_radius_mm"]<=q["inlet_radius_mm"]:raise ValueError("invalid cavity")
        wall=min(R-q["center_offset_mm"]-q["inlet_radius_mm"],R+(r-R)*q["depth_mm"]/L-q["center_offset_mm"]-q["distal_radius_mm"])
        lig=math.sqrt(3)*q["center_offset_mm"]-2*q["inlet_radius_mm"]
        if min(wall,lig)<1.5:raise ValueError("nominal ligament below research gate")
        spec["fea"]=bool(fea)
        key=uuid.uuid4().hex;folder=self.root/key;folder.mkdir()
        doc={"version":1,"id":key,"kind":"BR-002","spec":spec}
        self.write(folder/"proposal.json",doc)
        return {"id":key,"sha256":digest(doc),"state":"PROPOSED","nominal_wall_mm":wall,"nominal_ligament_mm":lig}
    def run_arm(self,key):
        p=self.directory(key);doc=self.inspect(key)
        if doc.get("kind")!="BR-002":raise ValueError("wrong proposal kind")
        approval=self.read(p/"approval.json")
        if approval["id"]!=key or approval["sha256"]!=digest(doc):raise ValueError("approval mismatch")
        self.write(p/"started.json",{"id":key,"sha256":digest(doc)})
        self.write(p/"spec.json",doc["spec"])
        try:
            r=subprocess.run([sys.executable,str(CASE/"agent_generate.py"),str(p/"spec.json"),str(p/"result")],cwd=CASE,capture_output=True,text=True,timeout=300)
            if r.returncode:raise RuntimeError("candidate generation failed: "+r.stderr[-1500:])
            report=self.read(p/"result/summary.json")
            if report["state"]!="GENERATED":raise ValueError("unexpected result")
            self.write(p/"completed.json",{"id":key,"state":"GENERATED"})
        except Exception:
            self.write(p/"failed.json",{"id":key,"state":"FAILED"})
            raise
        return self.result_arm(key)
    def result_arm(self,key):
        p=self.directory(key);self.read(p/"completed.json")
        return self.read(p/"result/summary.json")
def make_server(store):
    server=FastMCP("BioRobot Research Agent")
    @server.tool()
    def octopus_defaults()->dict:return store.defaults()
    @server.tool()
    def propose_octopus(arm:dict|None=None,chambers:dict|None=None,fea:bool=False)->dict:
        """Stage a bounded passive CAD, cavities and split-negative candidate, optional small-displacement FE study."""
        return store.propose_arm(arm,chambers,fea)
    @server.tool()
    def inspect_octopus(job_id:str)->dict:return store.inspect(job_id)
    @server.tool()
    def execute_approved_octopus(job_id:str)->dict:return store.run_arm(job_id)
    @server.tool()
    def read_octopus_result(job_id:str)->dict:return store.result_arm(job_id)
    return server
if __name__=="__main__":
    # Separate from HumanBio; local Qt review uses the same directory.
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument("--workspace",type=Path,default=ROOT/"agent_jobs");a=parser.parse_args()
    make_server(RobotJobs(a.workspace)).run(transport="stdio")
