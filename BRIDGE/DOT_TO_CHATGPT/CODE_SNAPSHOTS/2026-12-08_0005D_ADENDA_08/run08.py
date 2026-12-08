"""Metapod-only preflight, three sequential focal observations, fail-closed classifier."""
import hashlib,json,os,re,struct,subprocess,sys
from pathlib import Path
C=Path(__file__).parent
P=C.parent
H=P/"Stadium03C-0005D-Adenda06"
A=P/"Stadium03C-0005D-Adenda07/A"
W=Path(os.environ["TEMP"])/"StadiumS-Bridge-Public-20261207"
sys.path.insert(0,str(H))
import run06 as r
import numpy as np
read,sha=r.read,r.sha
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+"\n")
def git(w,*a):return subprocess.check_output(["git","-C",str(w),*a],text=True).strip()
def bits(v):return struct.unpack("<I",struct.pack("<f",v))[0]
def f32(v):return struct.unpack("<f",struct.pack("<I",v))[0]
def hx(v):return f"0x{v:08x}"
path07="BRIDGE/DOT_TO_CHATGPT"
slug07="2026-12-08_0005D_ADENDA_07"
log07=W/path07/"LOGS"/slug07
code07=W/path07/"CODE_SNAPSHOTS"/slug07
pub=read(log07/"A/A-GPU.json")
before=[i for i in pub if i["species"]=="011"]
assert [o["rep"] for o in before]==[0,1,2]
baseline=r.read(r.OLD/r.NAMES[11]/"FitDrawEvidence.json")
glb,source,_=r.local_asset(11,baseline)
ps=lambda c: subprocess.check_output(["powershell","-NoProfile","-Command",c],text=True).strip()
def verify():
 manifests={}
 for n in ("06","07"):
    path=W/path07/"CODE_SNAPSHOTS"/f"2026-12-08_0005D_ADENDA_{n}/MANIFEST.json"
    files=read(path)["files"]
    assert all(sha(W/p)==x["sha256"] and (W/p).stat().st_size==x["bytes"] for p,x in files.items())
    manifests[n]=dict(sha256=sha(path),files=len(files))
 assert sha(A/"A-GPU.json")==sha(log07/"A/A-GPU.json")
 for n in ("geom07.hpp","build_geom07.py"):assert (A/n).read_text().rstrip()==(code07/"A"/n).read_text().rstrip()
 for rep,p in enumerate(before):
    a=A/f"011-SO-{rep}"
    d=p["actual_geometry"][0]
    assert p==read(a/"Measure.json") and sha(a/"scene.log")==p["receipt_sha256"]
    assert sha(a/"indices/draw-1.private-ib")==d["bound_ib_sha256"]
    assert sha(a/"indices/draw-1.private-so")==d["stream_sha256"]
    q=np.fromfile(a/"2_0.probe",dtype="<f4").reshape(4,9,4)
    for j,k in enumerate(p["same_rgba_depth_id_uv_all_four"]):
        assert [round(float(z)*255) for z in q[j,0]]==k["rgba"] and bits(q[j,1,0])==bits(k["d32"]) and q[j,2].tolist()==k["id"]
    bg=next(i for i in r.base if i["species"]=="011" and i["rep"]==rep)
    assert sha(glb)==bg["pins"]["scene"]["glb"] and sha(source)==bg["pins"]["scene"]["blender"]
 h=read(H/"Host/Pin.json"); a=A/"Build011"; pin=read(a/"Pin.json"); b=H/"Build011"
 assert sha(a/"native_audit.cpp")==pin["source"] and sha(a/"audit.dll")==pin["dll"]==before[0]["dll_sha256"] and sha(A/"geom07.hpp")==pin["header"]
 assert sha(a/"bio_shader.hpp")==sha(b/"bio_shader.hpp")==pin["old"]["shader"]
 assert sha(H/"Host/audit.exe")==h["exe"]==before[0]["host_sha256"] and sha(H/"Host/source.cpp")==h["source"]
 assert sha(H/"same_draw06.hpp")==h["header"]
 current=C/"Build011"; new=read(current/"Pin.json")
 assert sha(current/"native_audit.cpp")==new["source"] and sha(current/"audit.dll")==new["dll"]
 assert sha(current/"bio_shader.hpp")==pin["old"]["shader"] and sha(C/"geom07.hpp")==pin["header"]
 assert sha(r.a.production)==r.a.production_sha
 project=P/"StadionLab/StadiumHD_Renderer_004"
 return dict(bridge=git(W,"rev-parse","HEAD"),bridge_branch=git(W,"branch","--show-current"),
 source_branch=git(project,"branch","--show-current"),source_head=git(project,"rev-parse","HEAD"),source_status=git(project,"status","--short").splitlines(),
 hashes=dict(production_exe=sha(r.a.production),glb=sha(glb),blender=sha(source),shader=pin["old"]["shader"],DLL_07=pin["dll"],DLL_08=new["dll"],audit_08_cpp=new["source"],host=h["exe"],host_cpp=h["source"],IB=before[0]["actual_geometry"][0]["bound_ib_sha256"],SO=before[0]["actual_geometry"][0]["stream_sha256"],pre_hlsl=sha(C/"depth08.hlsl"),pre_hpp=sha(C/"depth08.hpp"),observer=sha(C/"run08.py"),build=sha(C/"build08.py"),manifests=manifests))
def snapshot():
 raw=ps("Get-Process | Where-Object ProcessName -match 'godot|blender|opencode|audit|stadion' | Select-Object ProcessName,Id | ConvertTo-Json -Compress -AsArray".replace(" -AsArray",""))
 return dict(timestamp_utc=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),
  local_processes=json.loads(raw or '[]'),free_RAM_KiB=int(ps("(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory")),
  gpu=subprocess.check_output(["nvidia-smi","--query-gpu=name,utilization.gpu,memory.free","--format=csv,noheader,nounits"],text=True).strip())
def exact(line,p):return [re.sub(r"\b(tick|stamp|epoch)=\d+","",i) for i in line.splitlines() if i.startswith(p)]
def run(rep,checks):
 folder=C/f"R{rep}"
 if (folder/"Result.json").exists():return read(folder/"Result.json")
 if folder.exists():raise RuntimeError("Interrupted run retained; inspect rather than relaunch automatically")
 start=snapshot()
 guard=r.a.ready()
 env=r.a.v.stage(folder,[dict(dex=11,path=str(glb),sha256=sha(glb),clip={})]);env.pop("PORT_HD_IRIS_AUDIT",None)
 i=folder/"indices";i.mkdir()
 fit=baseline["fit"]
 env.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",PORT_HD_QA_FRAME_FIT=" ".join(map(str,[11,fit["model_scale"],*fit["model_translation"]])),
    PORT_HD_BIOCHAO_MAPS=str(r.a.old/"011/Build011/raw"),PORT_HD_BIOCHAO_VISIBILITY="offline",PORT_HD_QA_DEPTH_TIES="last",
    PORT_HD_QA_CLONE="original",PORT_HD_QA_CLONE_OUT=str(i),PORT_QA05_COLOR_SRV="1",PORT_QA06_TRACE="1",PORT_QA07_SO_DIR=str(i))
 (folder/"shared.plan").write_text("2_0 11 0 0 0 0 0 135 0 0 0 0\n")
 (folder/"points.txt").write_text("547 437\n")
 exe=H/"Host/audit.exe";dll=C/"Build011/audit.dll"
 scene=folder/"scene.log"
 with scene.open("xb") as f:subprocess.run([str(exe),str(folder),str(dll),"hidden"],env=env,cwd=folder,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=r.old.flags)
 log=scene.read_text()
 p=before[rep]; old=A/f"011-SO-{rep}"
 draw=p["actual_geometry"][0]
 assert exact(log,"[qa-frame]")==[p["frame"]] and exact(log,"[qa-state]")==p["draw_state"] and exact(log,"[qa07-draw]")==[draw["state"]]
 for head in ("[qa-draw]","[desc]","[hr]", "[qa06]"):
    assert exact(log,head)==exact((old/"scene.log").read_text(),head),head
 assert log.count("[qa08] pretest ")==1
 assert sha(i/"draw-1.private-ib")==draw["bound_ib_sha256"] and sha(i/"draw-1.private-so")==draw["stream_sha256"]
 ind=np.fromfile(i/"draw-1.private-ib",dtype="<u4").reshape(-1,3)
 data=np.fromfile(i/"pre.private",dtype="<u4").reshape(len(ind),4,8)
 assert (data[:,:,0]<=1).all()
 tgt={q["triangle_local"]:q for q in draw["focal_candidates"] if q["triangle_local"] in (1902,2531)}
 assert sorted(tgt)==[1902,2531] and all(ind[k].tolist()==q["triplet_local"] for k,q in tgt.items())
 probe=np.fromfile(folder/"2_0.probe",dtype="<f4").reshape(4,9,4)
 control=np.fromfile(old/"2_0.probe",dtype="<f4").reshape(4,9,4)
 a1=[]
 def row(n,j):
    ct,prim,sid,cov,z,x,y,mark=map(int,data[n,j])
    if not ct:return dict(id=n,sample=j,covered=False)
    assert prim==n and sid==j and cov&(1<<sid) and mark==1
    return dict(id=n,sample=j,covered=True,coverage_mask=cov,xy=[f32(x),f32(y)],pre_float32=f32(z),pre_hex=hx(z),expected_D32_hex=hx(z))
 for n in range(len(ind)):
    for j in range(4):
        if data[n,j,0] or n in tgt:a1.append(row(n,j))
 a2=[]
 for j in range(4):
    v=probe[j]; k=control[j]; pos=(np.array([547.5,437.5])+v[1,1:3]).tolist()
    win=int(v[2,0]); z=bits(v[1,0])
    w=row(win,j)
    a2.append(dict(sample=j,identity=v[2].tolist(),physical_xy=pos,rgba=[round(float(t)*255) for t in v[0]],D32=float(v[1,0]),D32_hex=hx(z),
        same_Ad07_RGBA8=bool(v[0].tobytes()==k[0].tobytes()),same_Ad07_D32=bool(v[1,:1].tobytes()==k[1,:1].tobytes()),same_Ad07_ID_and_coverage=bool(v[2].tobytes()==k[2].tobytes()),
        same_Ad07_pattern=bool(v[1,1:].tobytes()==k[1,1:].tobytes()),A1_winner_observation=w,
        A1_winner_matches_D32=bool(w.get("pre_hex")==hx(z)),A1_winner_matches_XY=bool(w.get("xy")==pos),A1_winner_matches_coverage=bool(w.get("coverage_mask")==int(v[2,3]))))
 out=dict(rep=rep,prelaunch=start,guard=guard,hashes=dict(scene=sha(scene),gpu_pre=sha(i/"pre.private"),gpu_replay=sha(folder/"2_0.probe"),gpu07=sha(old/"2_0.probe"),IB=sha(i/"draw-1.private-ib"),SO=sha(i/"draw-1.private-so")),
 draws=dict(original_states=exact(log,"[qa-state]"),pretest=exact(log,"[qa08]"),identity=exact(log,"[qa07-draw]"),frame=exact(log,"[qa-frame]")),
 mapping={str(n):dict(primitive_id=n,tri_order=n,triplet=ind[n].tolist(),evidence07=v) for n,v in tgt.items()},A1=a1,A2=a2)
 save(folder/"Result.json",out)
 print("replica",rep,"A1 focal",*[row(n,0) for n in tgt], "A2 checks",[(q["A1_winner_matches_D32"],q["A1_winner_matches_XY"],q["A1_winner_matches_coverage"]) for q in a2],flush=True)
 return out
def decide(runs):
 if len(runs)!=3:return "UNRESOLVED"
 if not all(q["A1"]==runs[0]["A1"] and q["A2"]==runs[0]["A2"] for q in runs):return "INSTRUMENTATION_INVALID"
 for q in runs[0]["A2"]:
    if not all(q[f] for f in ("same_Ad07_RGBA8","same_Ad07_D32","same_Ad07_ID_and_coverage","same_Ad07_pattern")):return "INSTRUMENTATION_INVALID"
    if not all(q[f] for f in ("A1_winner_matches_D32","A1_winner_matches_XY","A1_winner_matches_coverage")):return "UNRESOLVED"
 m=[q for q in runs[0]["A1"] if q["sample"]==0 and q["id"] in (1902,2531)]
 if len(m)!=2:return "UNRESOLVED"
 if any(q["covered"] and q["xy"]!=[547.375,437.125] for q in m):return "UNRESOLVED"
 if sum(q["covered"] for q in m)==1:return "COVERAGE_ONLY"
 if not all(q["covered"] for q in m):return "UNRESOLVED"
 winner=runs[0]["A2"][0]
 if min(q["pre_float32"] for q in runs[0]["A1"] if q["sample"]==0 and q["covered"])!=winner["D32"]:return "DRAW_OR_STATE_EFFECT"
 if winner["identity"][0]!=2531 or winner["D32_hex"]!=m[1]["expected_D32_hex"]:return "DRAW_OR_STATE_EFFECT"
 if m[0]["pre_hex"]==m[1]["pre_hex"]:return "DEPTH_TIE_CONFIRMED"
 return "DEPTH_DIFFERENCE" if m[1]["pre_float32"]<m[0]["pre_float32"] else "DRAW_OR_STATE_EFFECT"
if __name__=="__main__":
 checks=verify()
 ss=snapshot()
 if not (C/"Preflight.json").exists():save(C/"Preflight.json",dict(integrity=checks,resources=ss,required={"RAM_KiB":2406400,"VRAM_MiB":1400,"GPU_pct_exclusive":35}))
 results=[]
 for rep in range(3):
    results.append(run(rep,checks))
    save(C/"Results.json",dict(classification=decide(results),replicas=results))
 assert verify()==checks
 print(decide(results),flush=True)


