"""Run neutral/OM-mask diagnostics after main Caterpie/Metapod acceptance."""
import os,subprocess,re,sys,json,hashlib
from pathlib import Path
from run_a04 import C,P,old,v,ready,read_planes,sha,read,minimum,exe,pins
from run_audit_0003 import local_asset, OLD, NAMES
d=10;k="010"
B=C/"OM010"
op=read(B/"Pin.json")
baseline=read(OLD/NAMES[d]/"FitDrawEvidence.json")
glb,source,vis=local_asset(d,baseline)
rows=read(C/"010-Results.json")
flag=sys.argv[1] if len(sys.argv)>1 else minimum[10]
suffix="-Full" if flag=="original" else ""
ref=next(q for q in rows if q["config"]==flag and q["mode"]=="E" and q["rep"]==0)
assert sha(B/"audit.dll")==op["dll"] and op["shader"]==ref["pins"]["shader"]
def filter_rows(data):return [{k:v for k,v in x.items() if k!="rgba_load_float"} for x in data]
baseline_samples=filter_rows(ref["series"]["independent"]["samples"])
def case(q,rep):
 path=C/f"OM-010-{q}-{rep}{suffix}"
 if (path/"Result.json").exists():return read(path/"Result.json")
 free=ready()
 env=v.stage(path,[dict(dex=d,path=str(glb),sha256=sha(glb),clip={})])
 env.pop("PORT_HD_IRIS_AUDIT",None)
 i=path/"indices";i.mkdir()
 fit=baseline["fit"]
 env.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",PORT_HD_QA_FRAME_FIT=" ".join(map(str,[d,fit["model_scale"],*fit["model_translation"]])),
  PORT_HD_BIOCHAO_MAPS=str(old/k/"Build010/raw"),PORT_HD_BIOCHAO_VISIBILITY="offline",PORT_HD_QA_DEPTH_TIES="last",
  PORT_HD_QA_CLONE=flag,PORT_HD_QA_CLONE_OUT=str(i),PORT_QA_MSAA_MODE="E",PORT_QA_MSAA_PS_BYTECODE=str(path/"ps_internal.dxbc"))
 if q!="all":env["PORT_QA_MSAA_OM_SAMPLE"]=str(q)
 (path/"shared.plan").write_text("3_0 10 0 0 0 0 0 180 0 0 0 0\n")
 with (path/"scene.log").open("xb") as f:
  subprocess.run([str(exe),str(path),str(B/"audit.dll"),"hidden"],env=env,cwd=path,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
 series,resolve=read_planes(path,"3_0",430,396)
 log=(path/"scene.log").read_text()
 desc=[x for x in log.splitlines() if x.startswith(("[qa-state]","[qa-draw]","[cmd]","[hr]","[desc]","[views]"))]
 expect=4294967295 if q=="all" else 1<<q
 assert len(re.findall(r"^\[qa-state\].* sample_mask="+str(expect)+r" ",log,re.M))==6
 rec=dict(q=q,rep=rep,shader_runtime_sha256=sha(path/"ps_internal.dxbc"),dll=op,scene=flag,series=series,resolve=resolve,resource_guard=free,commands=desc)
 compare=filter_rows(series["independent"]["samples"])
 if q=="all":rec["neutral"]=compare==baseline_samples and resolve==ref["rgba_resolve"]
 else:
  rec["mask_held"]=all(x["depth"]==1 and x["coverage_proxy"]==0 for j,x in enumerate(compare) if j!=q)
  rec["retained_equal"]=compare[q]==baseline_samples[q]
 (path/"Result.json").write_text(json.dumps(rec,indent=2))
 print(q,rep,[v["rgba"] for v in compare],resolve,rec.get("neutral"),rec.get("mask_held"),rec.get("retained_equal"),flush=True)
 return rec
if __name__=="__main__":
 obs=[]
 for r in range(3):obs.append(case("all",r))
 assert all(x["neutral"] for x in obs), "instrumented DXBC dump not neutral"
 for r in range(3):
  for q in range(4):obs.append(case(q,r))
 assert len({q["shader_runtime_sha256"] for q in obs})==1
 (C/f"OM-Results{suffix}.json").write_text(json.dumps(obs,indent=2))

