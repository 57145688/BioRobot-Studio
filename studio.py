"""Independent domain application; shared Core computation/UI only."""
from pathlib import Path
import sys,json
import tkinter as tk
ROOT=Path(__file__).resolve().parent
CORE=ROOT.parent/"BioSoft-Core"
sys.path.insert(0,str(CORE))
from biosoft_professional import ProfessionalStudio
TASKS=json.loads("{\"flower\":{\"group\":\"仿生设计\",\"label\":\"BR-001 五瓣花\",\"description\":\"生成基础仿生几何并导出 STEP/STL/GLB。\",\"steps\":[[\"examples/BR-001/generate.py\"]],\"output\":\"examples/BR-001/outputs\"},\"arm\":{\"group\":\"仿生设计\",\"label\":\"BR-002 章鱼腕\",\"description\":\"生成渐缩腕体与双排吸盘。\",\"steps\":[[\"examples/BR-002/generate.py\"]],\"output\":\"examples/BR-002/outputs\"},\"chambers\":{\"group\":\"功能结构\",\"label\":\"BR-002 三腔结构\",\"description\":\"重建外形、生成三腔及芯模，独立复核 STEP。几何研究，不含压力性能。\",\"steps\":[[\"examples/BR-002/generate.py\"],[\"examples/BR-002/generate_actuation.py\"],[\"examples/BR-002/verify_actuation.py\"]],\"output\":\"examples/BR-002/outputs/v02\"},\"tooling\":{\"group\":\"制造研究\",\"label\":\"BR-002 A/B负型\",\"description\":\"生成两半外部负型并校核。脱模与工艺尚待验证。\",\"steps\":[[\"examples/BR-002/generate.py\"],[\"examples/BR-002/generate_tooling.py\"]],\"output\":\"examples/BR-002/outputs/v03\"}}")
TASKS.update(json.loads("{\"fea\":{\"group\":\"有限元计算\",\"label\":\"BR-002 三腔腕体有限元\",\"description\":\"实际 STEP 体网格、根部固定、末端微位移；合成线弹性基准，非气压驱动预测。\",\"steps\":[[\"examples/BR-002/generate.py\"],[\"examples/BR-002/generate_actuation.py\"],[\"examples/BR-002/fea_arm.py\"]],\"output\":\"examples/BR-002/outputs/fea\"}}"))
TASKS.update(json.loads("{\"demold\":{\"group\":\"制造研究\",\"label\":\"BR-002 分型方向与倒扣筛查\",\"description\":\"复用实际STL与Trimesh射线求交，对X/Y分型方向进行两种采样密度的刚性筛查；不作制造放行。\",\"steps\":[[\"examples/BR-002/generate.py\"],[\"examples/BR-002/demold.py\"]],\"output\":\"examples/BR-002/outputs/demold\"}}"))
if __name__=="__main__" and "--qt" in sys.argv:
    from biosoft_qt_workbench import launch
    raise SystemExit(launch("BioRobot Studio",ROOT,TASKS))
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
    elif "--screenshot" in sys.argv:
        from PIL import ImageGrab
        key=sys.argv[sys.argv.index("--screenshot")+1]
        target=Path(sys.argv[sys.argv.index("--screenshot")+2])
        app.tree.selection_set(key);app.select((key,))
        root.update_idletasks();root.update()
        def capture():
            root.update_idletasks()
            x,y=root.winfo_rootx(),root.winfo_rooty()
            target.parent.mkdir(parents=True,exist_ok=True)
            ImageGrab.grab(bbox=(x,y,x+root.winfo_width(),y+root.winfo_height())).save(target)
            print("ACTUAL GUI SCREENSHOT",target)
            root.destroy()
        root.after(800,capture);root.mainloop()
    else:root.mainloop()
