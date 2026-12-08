"""Run three matched focal A/B pairs using the published 4x color SRV contract."""
import os,sys,json,subprocess,re,hashlib,struct
from pathlib import Path
import numpy as np
C=Path(__file__).parent
P=C.parent
B=P/"Stadium03C-0005D-Adenda05"
sys.path.insert(0,str(B))
import run05 as old
a=old.a
read,sha=a.read,a.sha
from run_audit_0003 import local_asset,OLD,NAMES
base=read(B/"Views-Receipts.json")
def guard_pins():
 old.protected()
 published=Path(os.environ["TEMP"])/"StadiumS-Bridge-Public-20261207"
 root=published/"BRIDGE/DOT_TO_CHATGPT"
 m=read(root/"CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_05/MANIFEST.json")
 for n,q in m["files"].items():assert sha(published/n)==q["sha256"]
 for k in ("010","011"):
  f=next(x for x in base if x["species"]==k and x["rep"]==0)
  assert sha(B/f"View-{k}-0"/(f["label"]+".samples"))==f["frame_sha"]
  assert sha(B/"Views/audit.exe")==f["pins"]["new"]["host"]
  assert sha(B/"Views/source.cpp")==f["pins"]["new"]["source"]
  assert sha(P/"Stadium03C-0005D-Adenda04/a04_readers.hpp")==f["pins"]["scene"]["new_header"]
  assert sha(Path("C:/Windows/System32/d3dcompiler_47.dll"))==next(x["sha256"] for x in read(B/"Environment.json")["runtime"] if x["name"]=="d3dcompiler_47.dll")
points=read(C/"Points.json")
def coords(k):return list(dict.fromkeys((p["x"],p["y"]) for p in points[k]))
def run(dex,trace,rep):
 k=f"{dex:03}"
 folder=C/f"{k}-{'MRT' if trace else 'Control'}-{rep}"
 if (folder/"Result.json").exists():return read(folder/"Result.json")
 baseline=read(OLD/NAMES[dex]/"FitDrawEvidence.json")
 glb,source,_=local_asset(dex,baseline)
 known=next(x for x in base if x["species"]==k and x["rep"]==rep)
 path=C/f"Build{k}"
 pin=read(path/"Pin.json");dll=path/"audit.dll";assert sha(dll)==pin["dll"]
 h=read(C/"Host/Pin.json");exe=C/"Host/audit.exe";assert sha(exe)==h["exe"]
 prev=a.old/k/f"Build{k}"
 assert sha(prev/"bio_shader.hpp")==known["pins"]["scene"]["shader"] and sha(glb)==known["pins"]["scene"]["glb"] and sha(source)==known["pins"]["scene"]["blender"]
 guard=a.ready()
 env=a.v.stage(folder,[dict(dex=dex,path=str(glb),sha256=sha(glb),clip={})]);env.pop("PORT_HD_IRIS_AUDIT",None)
 i=folder/"indices";i.mkdir()
 fit=baseline["fit"]
 env.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",PORT_HD_QA_FRAME_FIT=" ".join(map(str,[dex,fit["model_scale"],*fit["model_translation"]])),
    PORT_HD_BIOCHAO_MAPS=str(prev/"raw"),PORT_HD_BIOCHAO_VISIBILITY="offline",PORT_HD_QA_DEPTH_TIES="last",
    PORT_HD_QA_CLONE="original",PORT_HD_QA_CLONE_OUT=str(i),PORT_QA05_COLOR_SRV="1")
 if trace:env["PORT_QA06_TRACE"]="1"
 label,ang=("3_0",180) if dex==10 else ("2_0",135)
 (folder/"shared.plan").write_text(f"{label} {dex} 0 0 0 0 0 {ang} 0 0 0 0\n")
 xy=coords(k)
 (folder/"points.txt").write_text("".join(f"{x} {y}\n" for x,y in xy))
 with (folder/"scene.log").open("xb") as f:
  subprocess.run([str(exe),str(folder),str(dll),"hidden"],env=env,cwd=folder,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=old.flags)
 log=(folder/"scene.log").read_text()
 def canonical(lines,prefix):return [re.sub(r"\b(tick|stamp|epoch)=\d+","",l) for l in lines.splitlines() if l.startswith(prefix)]
 for head,v in known["states"].items():assert canonical(log,head)==v,head
 assert log.count("[qa06] focal planes read pre-resolve")==1
 original=B/f"View-{k}-{rep}"/(label+".samples")
 assert sha(original)==known["frame_sha"]
 data=np.memmap(original,mode="r",dtype=np.dtype([("rgba","u1",(4,)),("depth","<f4"),("xy","<f4",(2,))]),shape=(650,900,4))
 f=folder/(label+".probe")
 v=np.fromfile(f,dtype="<f4").reshape(len(xy),4,9 if trace else 2,4)
 out=[]
 for j,(x,y) in enumerate(xy):
  for sid in range(4):
   ow=data[y,x,sid]
   row=v[j,sid]
   rgba=[round(float(t)*255) for t in row[0]]
   z,ox,oy,idx=map(float,row[1])
   assert int(idx)==sid and (ox,oy)==tuple(map(float,ow["xy"]))
   eq=rgba==ow["rgba"].tolist() and z==float(ow["depth"])
   rec=dict(x=x,y=y,sample=sid,rgba=rgba,depth=z,offset=[ox,oy],baseline_rgba=ow["rgba"].tolist(),baseline_depth=float(ow["depth"]),neutral=eq)
   if trace:
    fields=("id","uv","derivatives","sample_before_manual_decode","sample_decoded","material_base","fragment_depth_lod_uv1")
    rec["side"]={n:[(float(v) if np.isfinite(v) else None) for v in m] for n,m in zip(fields,row[2:])}
   out.append(rec)
 outrow=dict(species=k,rep=rep,instrumented=trace,color_resource=dict(width=900,height=650,format=28,samples=4,quality=0,bind=40),guards=guard,
  records=out,pins=dict(host=h,dll=pin,baseline_view=known["frame_sha"],record_sha=sha(f),log_sha=sha(folder/"scene.log")),
  evidence=[l for l in log.splitlines() if l.startswith(("[qa06","[desc]","[hr]", "[qa-draw]", "[qa-state]"))])
 (folder/"Result.json").write_text(json.dumps(outrow,indent=2,allow_nan=False))
 print(k,trace,rep,sum(q["neutral"] for q in out),"/",len(out),flush=True)
 return outrow
if __name__=="__main__":
 guard_pins()
 out=[]
 for d in (10,11):
  for rep in range(3):
   for t in ((False,True) if rep%2==0 else (True,False)):out.append(run(d,t,rep))
 guard_pins()
 (C/"GPU-Results.json").write_text(json.dumps(out,indent=2))
