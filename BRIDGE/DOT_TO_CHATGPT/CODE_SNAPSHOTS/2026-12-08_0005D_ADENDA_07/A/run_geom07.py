"""Run three neutral focal SO observations with exact Adenda06 host and original indices."""
import json,os,sys,subprocess,re,hashlib
from pathlib import Path
import numpy as np
C=Path(__file__).parent
P=C.parent.parent
H=P/"Stadium03C-0005D-Adenda06"
sys.path.insert(0,str(H))
import run06 as r
from coverage07 import cover, target, read, sha
def run(k,rep):
 dex=int(k);x,y,sid=target[k]
 folder=C/f"{k}-SO-{rep}"
 if (folder/"Measure.json").exists():return read(folder/"Measure.json")
 h=read(H/"Host/Pin.json");exe=H/"Host/audit.exe";assert sha(exe)==h["exe"]
 build=C/f"Build{k}";dll=build/"audit.dll"; pin=read(build/"Pin.json"); assert sha(dll)==pin["dll"]
 baseline=r.read(r.OLD/r.NAMES[dex]/"FitDrawEvidence.json")
 glb,source,_=r.local_asset(dex,baseline)
 known=next(t for t in r.base if t["species"]==k and t["rep"]==rep)
 assert sha(glb)==known["pins"]["scene"]["glb"] and sha(source)==known["pins"]["scene"]["blender"]
 guard=r.a.ready()
 env=r.a.v.stage(folder,[dict(dex=dex,path=str(glb),sha256=sha(glb),clip={})]);env.pop("PORT_HD_IRIS_AUDIT",None)
 i=folder/"indices";i.mkdir()
 fit=baseline["fit"]
 env.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",PORT_HD_QA_FRAME_FIT=" ".join(map(str,[dex,fit["model_scale"],*fit["model_translation"]])),
    PORT_HD_BIOCHAO_MAPS=str(r.a.old/k/f"Build{k}"/"raw"),PORT_HD_BIOCHAO_VISIBILITY="offline",PORT_HD_QA_DEPTH_TIES="last",
    PORT_HD_QA_CLONE="original",PORT_HD_QA_CLONE_OUT=str(i),PORT_QA05_COLOR_SRV="1",PORT_QA06_TRACE="1",PORT_QA07_SO_DIR=str(i))
 label,ang=("3_0",180) if dex==10 else ("2_0",135)
 (folder/"shared.plan").write_text(f"{label} {dex} 0 0 0 0 0 {ang} 0 0 0 0\n")
 (folder/"points.txt").write_text(f"{x} {y}\n")
 scene=folder/"scene.log"
 with scene.open("xb") as f:subprocess.run([str(exe),str(folder),str(dll),"hidden"],env=env,cwd=folder,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=r.old.flags)
 log=scene.read_text()
 def canon(prefix):return [re.sub(r"\b(tick|stamp|epoch)=\d+","",line) for line in log.splitlines() if line.startswith(prefix)]
 for head,v in known["states"].items():assert canon(head)==v,head
 v=np.fromfile(folder/(label+".probe"),dtype="<f4").reshape(4,9,4)
 prior=read(H/f"{k}-MRT-{rep}"/"Result.json")
 checks=[]
 for j in range(4):
  old=next(t for t in prior["records"] if (t["x"],t["y"],t["sample"])==(x,y,j))
  cur=v[j]; rgba=[round(float(t)*255) for t in cur[0]]; z=float(cur[1,0])
  assert rgba==old["rgba"] and z==old["depth"] and tuple(cur[1,1:3])==tuple(old["offset"]) and j==cur[1,3],(k,rep,j,rgba,z,old)
  assert cur[2].tolist()==old["side"]["id"] and cur[3].tolist()==old["side"]["uv"]
  checks.append(dict(sample=j,rgba=rgba,d32=z,id=cur[2].tolist(),uv=cur[3].tolist()))
 cpu=read(C/"A-Coverage.json")[k];xy=np.array(cpu["physical_xy"])
 captures=[]
 for dx in cpu["draws"]:
  prg=dx["program"]; fp=i/f"draw-{prg}.private-so";ip=i/f"draw-{prg}.private-ib"
  if not dx["hits"]:continue
  assert fp.is_file() and ip.is_file()
  full=np.fromfile(fp,dtype=np.dtype([("clip","<f4",4),("id","<u4")])).reshape(-1,3)
  ib=np.fromfile(ip,dtype="<u4").reshape(-1,3)
  assert sha(ip)==dx["index_cpu_expanded_sha256"]
  ids=np.arange(len(full),dtype=np.uint32)
  assert all(np.array_equal(full["id"][:,j],ids) for j in range(3)),(k,prg,len(full))
  focus=[]
  for t in dx["hits"]:
   q=t["triangle_local"];v=full[q]["clip"].astype(float); assert ib[q].tolist()==t["triplet_local"]
   ndc=v[:,:3]/v[:,3:]; screen=np.stack(((ndc[:,0]+1)*450,(1-ndc[:,1])*325),axis=-1)
   grid=np.rint(screen*256)/256
   a,al,ai,ab=cover(screen,xy);e,tl,inside,b=cover(grid,xy)
   z0=float(ab@ndc[:,2]);z1=float(b@ndc[:,2])
   focus.append(dict(triangle_local=q,triplet_local=ib[q].tolist(),clip=v.tolist(),viewport=screen.tolist(),grid=grid.tolist(),
    unsnapped_edges=a,grid_edges=e,top_left=tl,covers_unsnapped=ai,covers_grid=inside,d32_unsnapped=np.float32(z0).item(),d32_grid=np.float32(z1).item(),
    clip_pass=bool(np.all(v[:,3]>0) and np.all(abs(ndc[:,:2])<=1) and np.all((ndc[:,2]>=0)&(ndc[:,2]<=1)))))
  states=[t for t in canon("[qa07-draw]") if f"program={prg} " in t];assert len(states)==1
  captures.append(dict(program=prg,draw_order=dx["order"],node=dx["node"],mesh=dx["mesh"],primitive=dx["primitive"],material=dx["material"],
   bound_ib_sha256=sha(ip),stream_sha256=sha(fp),triangles_verified=len(full),state=states[0],focal_candidates=focus))
 output=dict(species=k,rep=rep,hardware_guard=guard,host_sha256=h["exe"],dll_sha256=pin["dll"],receipt_sha256=sha(scene),same_rgba_depth_id_uv_all_four=checks,
   actual_geometry=captures,frame=canon("[qa-frame]")[0],draw_state=canon("[qa-state]"))
 (folder/"Measure.json").write_text(json.dumps(output,indent=2)+"\n")
 return output
if __name__=="__main__":
 r.guard_pins()
 out=[]
 for k in ("010","011"):
  for rep in range(3):
   q=run(k,rep);out.append(q);print(k,rep,"neutral",len(q["same_rgba_depth_id_uv_all_four"]),flush=True)
   (C/"A-GPU.json").write_text(json.dumps(out,indent=2)+"\n")
 r.guard_pins()
