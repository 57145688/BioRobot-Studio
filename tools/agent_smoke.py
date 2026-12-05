import asyncio,sys,tempfile,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from biorobot_agent import RobotJobs,make_server
from mcp.shared.memory import create_connected_server_and_client_session
async def main():
    with tempfile.TemporaryDirectory() as d:
        store=RobotJobs(d)
        async with create_connected_server_and_client_session(make_server(store)._mcp_server) as session:
            names={t.name for t in (await session.list_tools()).tools}
            assert "execute_approved_octopus" in names and "approve_local" not in names
            async def call(name,args,error=False):
                r=await session.call_tool(name,arguments=args)
                assert bool(r.isError)==error,str(r)
                if not error:return r.structuredContent or json.loads(r.content[0].text)
            p=await call("propose_octopus",{"arm":{"sucker_pairs":12}})
            await call("execute_approved_octopus",{"job_id":p["id"]},True)
            store.approve_local(p["id"],p["sha256"])
            r=await call("execute_approved_octopus",{"job_id":p["id"]})
            assert r["suckers"]==24 and r["tooling"]=="GEOMETRY_PASS" and r["solid_volume_mm3"]>0
            await call("execute_approved_octopus",{"job_id":p["id"]},True)
            print("BIOROBOT MCP PROFESSIONAL CANDIDATE PASS",json.dumps(r))
if __name__=="__main__":asyncio.run(asyncio.wait_for(main(),timeout=400))
