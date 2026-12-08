import os,sys,json,subprocess,re,hashlib,time
from pathlib import Path
C=Path(__file__).parent
P=C.parent
A=P/"Stadium03C-0005D-Adenda04"
sys.path.insert(0,str(A))
import run_a04 as a
from run_audit_0003 import local_asset, OLD, NAMES
sha=a.sha
read=a.read
env=dict(os.environ,PATH="F:/StadionLab/msys64/clang64/bin"+os.pathsep+os.environ["PATH"])
flags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS
def protected():
 for dex in (10,11):
  k=f"{dex:03}"
  pin=read(A/f"{k}-Results.json")[0]["pins"]
  p=a.old/k/f"Build{k}"
  for n,s in (("audit.dll","dll"),("bio_shader.hpp","shader"),("bio_maps.hpp","map_header"),("native_audit.cpp","dll_source")):
   assert sha(p/n)==pin[s],(k,n)
  glb,source,_=local_asset(dex,read(OLD/NAMES[dex]/"FitDrawEvidence.json"))
  assert sha(glb)==pin["glb"] and sha(source)==pin["blender"]
 assert sha(a.production)==a.production_sha
capbits=dict(render_target=0x4000,shader_sample=0x200,msaa_render_target=0x200000,msaa_load=0x400000,msaa_resolve=0x40000,depth_stencil=0x10000)
def caps():
 protected()
 out={}
 h=C/"Caps/audit.exe"
 pin=read(C/"Caps/Pin.json");assert sha(h)==pin["host"]
 for mode in ("nvidia","warp"):
  f=C/f"Caps-{mode}.log"
  if not f.exists():
   usage=a.ready()
   with f.open("xb") as fl:
    subprocess.run([str(h),mode],env=env,cwd=C,stdout=fl,stderr=subprocess.STDOUT,check=True,timeout=60,creationflags=flags)
  lines=f.read_text(errors="replace").splitlines()
  main=[]
  for t in lines:
   if t=="debug_begin":break
   main.append(t)
  r={}
  for n in ("device","ids","format","quality4","quality1","texture","rtv","dsv","srv","desc","debug_device","debug_queue"):
   r[n]=[list(map(int,l.split()[1:])) for l in main if l.startswith(n+" ")]
  r["adapter"]=[l[8:] for l in lines if l.startswith("adapter ")]
  r["debug_messages"]=[l for l in lines if l.startswith("debug ")]
  r["full_mask"]={str(fmt):dict(hr=f"0x{hr:08X}",mask=f"0x{value:08X}",capabilities={k:bool(value&b) for k,b in capbits.items()}) for fmt,hr,value in r["format"]}
  r["pin"]=pin;r["log_sha"]=sha(f)
  assert len(r["device"])==1 and len(r["format"])==4
  out[mode]=r
 def compatible(b):
  bit={x[0]:x[2] for x in b["format"] if x[1]==0}
  q={x[0]:x[2] for x in b["quality4"] if x[1]==0}
  return (b["device"][0][1]==0 and all(q.get(f,0)>=1 for f in (20,28)) and
    (bit.get(28,0)&0x644000)==0x644000 and (bit.get(20,0)&0x10000)!=0 and (bit.get(21,0)&0x400000)!=0 and
    [len(b[k]) for k in ("texture","rtv","dsv","srv")]==[6,3,1,3] and
    all(x[1]==0 for k in ("texture","rtv","dsv","srv") for x in b[k]) and
    all(x[4]==(1 if x[0]==6 else 4) and x[5]==0 for x in b["desc"]))
 out["compatible"]=compatible(out["nvidia"]) and compatible(out["warp"]) and out["nvidia"]["device"][0][2]==out["warp"]["device"][0][2]
 (C/"Capabilities.json").write_text(json.dumps(out,indent=2))
 print("caps pass",out["compatible"],[(m,out[m]["device"],out[m]["quality4"],out[m]["full_mask"]) for m in ("nvidia","warp")],flush=True)
 return out
pos0=read(P/"Stadium03C-0004/FixtureEvidence.json")["gpu"]["reported_offsets"]
def run(dex,device,srv,rep,dump=False):
 k=f"{dex:03}"
 tag={"010":"3_0","011":"2_0"}[k]
 fp=read(A/f"{k}-Results.json")
 hist=next(r for r in fp if r["config"]=="original" and r["rep"]==rep and r["mode"]=="E")
 folder=C/f"{k}-{device}-{int(srv)}-{rep}"
 if dump:folder=C/f"View-{k}-{rep}"
 if (folder/"Result.json").exists():return read(folder/"Result.json")
 mode="A" if dump else "E"
 pin=read(C/"Views/Pin.json");h=C/"Views/audit.exe";assert sha(h)==pin["host"]
 baseline=read(OLD/NAMES[dex]/"FitDrawEvidence.json")
 glb,source,_=local_asset(dex,baseline)
 assert sha(glb)==hist["pins"]["glb"] and sha(source)==hist["pins"]["blender"]
 build=a.old/k/f"Build{k}"
 dll=build/"audit.dll";assert sha(dll)==hist["pins"]["dll"]
 guard=a.ready()
 en=a.v.stage(folder,[dict(dex=dex,path=str(glb),sha256=sha(glb),clip={})])
 en.pop("PORT_HD_IRIS_AUDIT",None)
 i=folder/"indices";i.mkdir()
 fit=baseline["fit"]
 en.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",PORT_HD_QA_FRAME_FIT=" ".join(map(str,[dex,fit["model_scale"],*fit["model_translation"]])),
    PORT_HD_BIOCHAO_MAPS=str(build/"raw"),PORT_HD_BIOCHAO_VISIBILITY="offline",PORT_HD_QA_DEPTH_TIES="last",
    PORT_HD_QA_CLONE="original",PORT_HD_QA_CLONE_OUT=str(i),PORT_QA_MSAA_MODE=mode)
 if srv:en["PORT_QA05_COLOR_SRV"]="1"
 if dump:en["PORT_QA05_DUMP"]="1"
 (folder/"shared.plan").write_text(f"{tag} {dex} 0 0 0 0 0 {hist['yaw']} 0 0 0 0\n")
 with (folder/"scene.log").open("xb") as f:
  subprocess.run([str(h),str(folder),str(dll),"warp" if device=="warp" else "hidden"],env=en,cwd=folder,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=120,creationflags=flags)
 log=(folder/"scene.log").read_text()
 oldrow=next(p for p in (a.old/k).glob("Run-*/Result.json") if (r:=read(p))["config"]=="original" and r["repetition"]==rep)
 oldlog=(oldrow.parent/f"{k}-coverage/scene.log").read_text()
 assert sha(i/"1-original.ib")==read(oldrow)["buffers"][0]["original_sha256"]==sha(i/"1-bound.ib")
 def canonical(lines,prefix):return [re.sub(r"\b(tick|stamp|epoch)=\d+","",l) for l in lines.splitlines() if l.startswith(prefix)]
 vindex=3 if dex==10 else 2
 states={}
 for head in ("[qa-frame]","[qa-state]","[qa-bound]","[qa-draw]"):
  cur=canonical(log,head);ref=canonical(oldlog,head)
  assert cur and cur==ref[vindex*len(cur):(vindex+1)*len(cur)],head
  states[head]=cur
 x,y=hist["pixel"]
 lanes,res=a.read_planes(folder,tag,x,y)
 samples=next(iter(lanes.values()))["samples"]
 assert "[desc] source rgba 900 650 28 4 0 "+str(40 if srv else 32)+" " in log
 assert "[desc] source d32 900 650 19 4 0 64 " in log
 row=dict(species=k,device=device,color_srv=srv,rep=rep,frame_dump=dump,mode=mode,label=tag,pixel=[x,y],guard=guard,states=states,
          samples=samples,resolve=res,lut=next(iter(lanes.values()))["resolve_lut"],positions_match=[q["offset"] for q in samples]==pos0,
          commands=[l for l in log.splitlines() if l.startswith(("[cmd]","[hr]","[desc]","[views]","[limit]","[qa-target]"))],
          pins=dict(scene=hist["pins"],new=pin),index_sha=sha(i/"1-original.ib"),focal_load_sha=next(iter(lanes.values()))["sha256"],
          frame_sha=sha(folder/(tag+".samples")) if dump else None,resolved_sha=sha(folder/(tag+".rgba")))
 (folder/"Result.json").write_text(json.dumps(row,indent=2))
 print(k,device,srv,rep,dump,[x["rgba"] for x in samples],res,row["positions_match"],flush=True)
 return row
if __name__=="__main__":
 if sys.argv[1]=="caps":caps();sys.exit()
 protected()
 out=read(C/"Capabilities.json")
 if sys.argv[1]=="views":
  # Reuse the published NVIDIA baseline; only capture the corrected experimental surfaces.
  rows=[run(d,"nvidia",True,r,True) for d in (10,11) for r in range(3)]
  (C/"Views-Receipts.json").write_text(json.dumps(rows,indent=2))
 elif out["compatible"]:
  # Base NVIDIA receipts are reused, not rerendered as a new control.
  rows=[]
  for rep in range(3):
   for dex in (10,11):
    for srv in ([False,True] if rep%2==0 else [True,False]):
     q=run(dex,"warp",srv,rep)
     rows.append(q)
     if not q["positions_match"]:
      (C/"Warp-NonComparable.json").write_text(json.dumps(rows,indent=2));sys.exit(0)
  (C/"Warp-Results.json").write_text(json.dumps(rows,indent=2))
 protected()

