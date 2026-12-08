import os,sys,json,subprocess,re,hashlib,time,struct,random
from pathlib import Path
C=Path(__file__).parent
P=C.parent
sys.path.insert(0,str(P/"Stadium03C-0005C"))
import depth_candidate as tie
from compare_family import v
from instrument_0003 import sha, read
old=P/"Stadium03C-0005D-Adenda02"
exe=C/"Host/audit.exe"
pins=read(C/"Host/Pin.json")
assert sha(exe)==pins["new_host"]
output_suffix=""
lut=read(P/"Stadium03C-0004/FixtureEvidence.json")["lut_for_sweep"]
production=Path("F:/pokemon estadium/stadion.exe")
production_sha="2c24e132a10a7a70395c6fd2412337938cdc4718d264b2b3c6992eb122c41e31"
assert sha(production)==production_sha
minimum={10:"keep:98,111,112",11:"keep:27,28,29,64,65,148,167,168,172"}
def ready():
 end=time.monotonic()+360
 while True:
  r=subprocess.check_output(["powershell","-NoProfile","-Command","(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory; if(Get-Process audit,'*stadion*','godot*console*','blender*' -ErrorAction SilentlyContinue){'BUSY'}"],text=True).split()
  free,gpu=map(int,subprocess.check_output(["nvidia-smi","--query-gpu=memory.free,utilization.gpu","--format=csv,noheader,nounits"],text=True).strip().split(","))
  if int(r[0])>=2406400 and free>=1400 and gpu<35 and 'BUSY' not in r:return [int(r[0]),free,gpu]
  if time.monotonic()>=end:raise RuntimeError("guard: "+str((r,free,gpu)))
  time.sleep(10)
def read_planes(folder,label,x,y,w=900):
 rows={}
 for f in sorted(folder.glob(label+"-*")):
  if f.suffix not in (".packed",".fixed"):continue
  if f.suffix==".packed":arr=[dict(rgba=list(t[:4]),depth=t[4],offset=list(t[5:]),coverage_proxy=t[3]) for t in struct.iter_unpack("<4B3f",f.read_bytes())]
  else:
   arr=[]
   for i,t in enumerate(struct.iter_unpack("<7fI",f.read_bytes())):
    assert t[7]==i
    vals=[round(p*255) for p in t[:4]]
    arr.append(dict(rgba=vals,depth=t[4],offset=list(t[5:7]),coverage_proxy=vals[3],rgba_load_float=list(t[:4])))
  assert len(arr)==4
  rows[f.stem.split("-",1)[1]]=dict(samples=arr,resolve_lut=[lut[sum(t["rgba"][i] for t in arr)] for i in range(4)],sha256=sha(f))
 with (folder/(label+".rgba")).open("rb") as f:f.seek((y*w+x)*4); resolved=list(f.read(4))
 return rows,resolved
def view(folder,k,label,x,y):
 f=folder/f"{k}-coverage"
 with (f/(label+".samples")).open("rb") as g:
  g.seek((900*y+x)*64);buf=g.read(64)
 with (f/(label+".rgba")).open("rb") as g:
  g.seek((900*y+x)*4);resolved=list(g.read(4))
 return [dict(rgba=list(t[:4]),depth=t[4],offset=list(t[5:]),coverage_proxy=t[3]) for t in struct.iter_unpack("<4B3f",buf)],resolved
def run(dex,mode,flag,rep):
 k=f"{dex:03}"
 key=hashlib.sha256(flag.encode()).hexdigest()[:16]
 orig=old/k/f"Run-{key}-{rep}"
 hist=read(orig/"Result.json")
 histdir=orig/f"{k}-coverage"
 old_log=(histdir/"scene.log").read_text()
 build=old/k/f"Build{k}"; dll=build/"audit.dll"
 assert sha(dll)==hist["pins"]["dll"]
 b0=read(P/"Stadium03C-0005D"/f"Focal-{k}.json")
 base=tie.base
 # Resolve source through the exact capture function, without changing its input.
 from run_audit_0003 import local_asset as local, OLD, NAMES
 baseline=read(OLD/NAMES[dex]/"FitDrawEvidence.json")
 glb,source,vis=local(dex,baseline)
 assert sha(glb)==hist["pins"]["glb"] and sha(source)==hist["pins"]["blender"]
 x,y=hist["pixel"]
 label="3_0" if dex==10 else "2_0"
 folder=C/f"{k}-{key}-{mode}-{rep}{output_suffix}"
 if (folder/"Result.json").exists():return read(folder/"Result.json")
 resources=ready()
 # v.stage creates the folder
 idx=folder/"indices"
 env=v.stage(folder,[dict(dex=dex,path=str(glb),sha256=hist["pins"]["glb"],clip={})])
 idx.mkdir()
 env.pop("PORT_HD_IRIS_AUDIT",None)
 fit=baseline["fit"]
 env.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",PORT_HD_QA_FRAME_FIT=" ".join(map(str,[dex,fit["model_scale"],*fit["model_translation"]])),
            PORT_HD_BIOCHAO_MAPS=str(build/"raw"),PORT_HD_BIOCHAO_VISIBILITY="offline",PORT_HD_QA_DEPTH_TIES="last",
            PORT_HD_QA_CLONE=flag,PORT_HD_QA_CLONE_OUT=str(idx),PORT_QA_MSAA_MODE=mode)
 (folder/"shared.plan").write_text(f"{label} {dex} 0 0 0 0 0 {hist['yaw_deg']} 0 0 0 0\n")
 with (folder/"scene.log").open("xb") as f:
  subprocess.run([str(exe),str(folder),str(dll),"hidden"],env=env,cwd=folder,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
 log=(folder/"scene.log").read_text()
 def canonical(lines,prefix):
  return [re.sub(r"\b(tick|stamp|epoch)=\d+","",l) for l in lines.splitlines() if l.startswith(prefix)]
 for prefix in ("[qa-target]","[qa-draw]","[qa-state]","[qa-binding]"):
  a=canonical(log,prefix); b=canonical(old_log,prefix)
  if a: assert a==b[-len(a):] or all(q in b for q in a),(prefix,a[:1],b[:1])
 assert canonical(log,"[qa-draw]")
 # Signed receipt checks actual GPU-bound index bytes; same copy recipe as Adenda 02.
 assert sha(idx/"1-original.ib")==hist["buffers"][0]["original_sha256"]
 assert sha(idx/"1-bound.ib")==hist["buffers"][0]["clone_sha256"]
 trace=next(z for z in log.splitlines() if z.startswith("[qa-clone]"))
 assert "calls=1" in trace
 modes,resolved=read_planes(folder,label,x,y)
 oldrows,oldres=view(orig,k,label,x,y)
 def comparable(arr):return [{q:x for q,x in r.items() if q!="rgba_load_float"} for r in arr]
 result=dict(species=k,pixel=[x,y],yaw=hist["yaw_deg"],mode=mode,config=flag,rep=rep,resources=resources,
  rgba_resolve=resolved,historical_resolve=oldres,historical=oldrows,series=modes,
  matches_historical={m:comparable(s["samples"])==oldrows for m,s in modes.items()},diff=resolved!=oldres,
  commands=[l for l in log.splitlines() if l.startswith(("[cmd]","[hr]","[desc]","[views]","[limit]"))],
  pins=dict(hist["pins"],new_host=pins["new_host"],new_source=pins["new_source"],new_header=pins["new_header"]),
  fixed_draw_state=hist["state"],sample_receipt=sha(orig/"Result.json"),production_sha256=production_sha)
 (folder/"Result.json").write_text(json.dumps(result,indent=2))
 print(k,mode,flag,rep,{m:[a["rgba"] for a in s["samples"]] for m,s in modes.items()},resolved,flush=True)
 return result
if __name__=="__main__":
 dex=int(sys.argv[1])
 if len(sys.argv)>2:
  run(dex,sys.argv[2],sys.argv[3] if len(sys.argv)>3 else "original",int(sys.argv[4]) if len(sys.argv)>4 else 0)
 else:
  assert (C/"FixtureResults.json").exists(), "validate fixture first"
  variants=["C","A","B","D","E","S"] if dex==10 else ["C","A","E"]
  if dex==11:
   assert (C/"010-Results.json").exists()
  flags=[minimum[dex],"original"]
  if dex==10:flags+=["keep:98,111","keep:98,112","keep:111,112"]
  allrows=[]
  for flag in flags:
   for rep in range(3):
    order=variants.copy();random.Random(404+rep).shuffle(order)
    if rep==0:order.remove("C");order.insert(0,"C")
    for mode in order:
     row=run(dex,mode,flag,rep);allrows.append(row)
     if mode=="C":assert row["matches_historical"]["historical"] and not row["diff"], "historical path mismatch; stop"
  assert sha(production)==production_sha
  (C/f"{dex:03}-Results.json").write_text(json.dumps(allrows,indent=2))



