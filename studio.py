"""Independent domain application; shared Core computation/UI only."""
from pathlib import Path
import sys,json
import tkinter as tk
ROOT=Path(__file__).resolve().parent
CORE=ROOT.parent/"BioSoft-Core"
sys.path.insert(0,str(CORE))
from biosoft_professional import ProfessionalStudio
TASKS=json.loads("{\"flower\":{\"group\":\"仿生设计\",\"label\":\"BR-001 五瓣花\",\"description\":\"生成基础仿生几何并导出 STEP/STL/GLB。\",\"steps\":[[\"examples/BR-001/generate.py\"]],\"output\":\"examples/BR-001/outputs\"},\"arm\":{\"group\":\"仿生设计\",\"label\":\"BR-002 章鱼腕\",\"description\":\"生成渐缩腕体与双排吸盘。\",\"steps\":[[\"examples/BR-002/generate.py\"]],\"output\":\"examples/BR-002/outputs\"},\"chambers\":{\"group\":\"功能结构\",\"label\":\"BR-002 三腔结构\",\"description\":\"重建外形、生成三腔及芯模，独立复核 STEP。几何研究，不含压力性能。\",\"steps\":[[\"examples/BR-002/generate.py\"],[\"examples/BR-002/generate_actuation.py\"],[\"examples/BR-002/verify_actuation.py\"]],\"output\":\"examples/BR-002/outputs/v02\"},\"tooling\":{\"group\":\"制造研究\",\"label\":\"BR-002 A/B负型\",\"description\":\"生成两半外部负型并校核。脱模与工艺尚待验证。\",\"steps\":[[\"examples/BR-002/generate.py\"],[\"examples/BR-002/generate_tooling.py\"]],\"output\":\"examples/BR-002/outputs/v03\"}}")
if __name__=="__main__":
    root=tk.Tk()
    app=ProfessionalStudio(root,"BioRobot Studio","柔性机器人 · 仿生几何 · 制造候选",ROOT,TASKS)
    if "--smoke" in sys.argv:
        root.update_idletasks();root.update()
        assert app.selected in TASKS
        assert root.cget("menu")
        for key,task in TASKS.items():
            app.select((key,))
            assert app.heading.get()==task["label"]
            for step in task["steps"]:assert (ROOT/step[0]).is_file()
        print("PROFESSIONAL GUI SMOKE PASS",len(TASKS))
        root.destroy()
    else:root.mainloop()
