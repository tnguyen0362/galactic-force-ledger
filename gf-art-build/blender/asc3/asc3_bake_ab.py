# A/B queue on Synth -> tex_test. Variants run sequentially via timer; per-stage times logged.
import bpy, time, os
B=r"C:\Users\tnguy\gf-art-build\blender"; LOG=os.path.join(B,"out_asc3","bake_ab.log"); open(LOG,"w").close()
def L(s): open(LOG,"a").write(s+"\n")
ns={"__name__":"m"}; exec(open(os.path.join(B,"asc3","asc3_bake.py"),encoding="utf-8").read(),ns)
ns["TEXDIR"]=os.path.join(B,"out_asc3","tex_test"); os.makedirs(ns["TEXDIR"],exist_ok=True)
V=[("base12",12,{"persistent":False,"adaptive":True}),("persist12",12,{"persistent":True,"adaptive":True}),("noadapt12",12,{"persistent":False,"adaptive":False}),("s48",48,{"persistent":False,"adaptive":True}),("s48_persist",48,{"persistent":True,"adaptive":True})]
def run():
    if not V: L("ALLDONE"); return None
    n,sm,o=V.pop(0); ns["OPTS"].clear(); ns["OPTS"].update(o)
    t=time.time()
    try:
        ns["bake_unit"]("Synth",samples=sm); L("%s samples=%d total %.0fs | %s"%(n,sm,time.time()-t,ns["TIMES"]))
        import shutil
        for k in ("BC","RM","N"): shutil.copy(os.path.join(ns["TEXDIR"],"GF_Asc3_Synth_%s.png"%k),os.path.join(ns["TEXDIR"],"ab_%s_%s.png"%(n,k)))
        shutil.copy(os.path.join(ns["TEXDIR"],"GF_Asc3_Synth_DBG_ao.png"),os.path.join(ns["TEXDIR"],"ab_%s_ao.png"%n))
    except Exception:
        import traceback; L("ERR "+traceback.format_exc()); return None
    return 0.5
bpy.app.timers.register(run,first_interval=0.5); print("queued")
