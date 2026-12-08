import json,subprocess
from pathlib import Path
C=Path(__file__).parent
for k in ("010","011"):
 p=json.loads((C.parent.parent/"Stadium03C-0004"/f"RefPlan-{k}.json").read_bytes())
 with (C/f"Private-Layers-{k}.log").open("xb") as f:
  subprocess.run([r"C:\Program Files\Blender Foundation\blender.exe","-b","--factory-startup","--disable-autoexec","--threads","1",p["source"],"--python-exit-code","17","--python",str(C/"layers07.py"),"--",k],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
