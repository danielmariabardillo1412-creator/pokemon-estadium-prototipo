"""Package only focal numeric receipts and own code, no protected assets."""
import hashlib,json,os,sys
from pathlib import Path
C=Path(__file__).parent
W=Path(sys.argv[1])
p=Path("BRIDGE/DOT_TO_CHATGPT")
slug="2026-12-08_0005D_ADENDA_08"
R=p/"REPORTS"/f"{slug}_PROFUNDIDAD_METAPOD.md"
L=p/"LOGS"/slug
S=p/"CODE_SNAPSHOTS"/slug
files={}
def put(dst,data):
 out=W/dst
 if out.exists():raise FileExistsError(out)
 out.parent.mkdir(parents=True,exist_ok=True)
 out.write_bytes(data)
 files[dst.as_posix()]=dict(sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
def js(dst,x):put(dst,(json.dumps(x,indent=2)+"\n").encode())
put(R,(C/"REPORT.md").read_bytes())
res=json.loads((C/"Results.json").read_bytes())
pre=json.loads((C/"Preflight.json").read_bytes())
def clean(snap):
 p=snap["local_processes"]
 if isinstance(p,dict):p=[p]
 snap["local_processes"]=[v["ProcessName"] for v in p]
clean(pre["resources"])
pre["initial"]={"free_RAM_KiB":2098524,"gpu_load_pct":13,"free_VRAM_MiB":3888,"gate":"BLOCKED_NO_LAUNCH"}
pre["rejected_setup"]={"reason":"early_DSV_format_check","draws":0,"expected_by_mistake":40,"actual":20,"gpu_observations":0}
for x in res["replicas"]:clean(x["prelaunch"])
js(L/"Preflight.json",pre)
js(L/"Results.json",res)
for n in ("build08.py","run08.py","geom07.hpp","depth08.hpp","depth08.hlsl","verify08.py","package08.py","REPRODUCIR.md"):
 put(S/n,(C/n).read_bytes())
js(S/"MANIFEST.json",dict(files=files.copy()))
