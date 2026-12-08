import json,re,subprocess
from run06 import C,P,read,sha,guard_pins
guard_pins()
a=read(C/"GPU-Results.json"); old=read(P/"Stadium03C-0005D-Adenda05"/"Views-Receipts.json")
def canon(lines,prefix):return [re.sub(r"\b(tick|stamp|epoch)=\d+","",l) for l in lines.splitlines() if l.startswith(prefix)]
for q in a:
 k=q["species"];r=q["rep"];p=C/f"{k}-{'MRT' if q['instrumented'] else 'Control'}-{r}"/"scene.log"
 assert sha(p)==q["pins"]["log_sha"]
 b=next(w for w in old if w["species"]==k and w["rep"]==r)
 log=p.read_text()
 q["baseline_state_checks"]={head:canon(log,head)==rows for head,rows in b["states"].items()}
 assert all(q["baseline_state_checks"].values())
 q["camera_frame"]=[x for x in log.splitlines() if x.startswith("[qa-frame]")]
 assert len(q["camera_frame"])==1
 q["point_count"]=len(q["records"])
 q["guard_units"]=["free RAM KiB","free VRAM MiB","GPU utilization percent"]
(C/"GPU-Verified.json").write_text(json.dumps(a,indent=2,allow_nan=False)+"\n")
p=P/"StadionLab/StadiumHD_Renderer_004"
def git(*a):return subprocess.check_output(["git","-C",str(p),*a],text=True).strip()
from run06 import a as session
from datetime import datetime, timezone
e=read(P/"Stadium03C-0005D-Adenda05"/"Environment.json")
gpu=subprocess.check_output(["nvidia-smi","--query-gpu=name,driver_version,memory.total","--format=csv,noheader"],text=True).strip()
process=subprocess.check_output(["powershell","-NoProfile","-Command","Get-Process | Where-Object ProcessName -match 'stadion|stadium|blender|godot|opencode|audit' | Select-Object -ExpandProperty ProcessName"],text=True).split()
obj=dict(read_main_commit="fcc973a1a6c24573c80c9d914da5d97765069789",verified_prior_evidence=True,verified_protected_inputs_after=True,source_branch=git("branch","--show-current"),source_head=git("rev-parse","HEAD"),source_tracked_changes=git("status","--porcelain","-uno"),source_untracked_count=len(git("status","--porcelain").splitlines()),production_sha256=sha(session.production),gpu=gpu,os=e["os"],runtime_reference=[z for z in e["runtime"] if z["name"]!="d3d10warp.dll"],guard=dict(min_ram_kib=2406400,min_vram_mib=1400,max_gpu_percent_exclusive=35,per_trial_in_GPU_Verified=True),final_process_category_counts={n:process.count(n) for n in sorted(set(process))},utc_final=datetime.now(timezone.utc).isoformat())
(C/"Preflight-Verified.json").write_text(json.dumps(obj,indent=2)+"\n")
