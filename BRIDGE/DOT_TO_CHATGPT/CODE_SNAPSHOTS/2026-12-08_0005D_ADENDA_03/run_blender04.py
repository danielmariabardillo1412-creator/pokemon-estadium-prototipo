import subprocess
from pathlib import Path
from run_a04 import C,P,read
blender=Path(r"C:\Program Files\Blender Foundation\blender.exe")
assert blender.exists()
for k in ("010","011"):
 if (C/f"Blender-Point-{k}.json").exists():continue
 p=read(P/"Stadium03C-0004"/f"RefPlan-{k}.json")
 with (C/f"Blender-Point-{k}.log").open("xb") as f:
  subprocess.run([str(blender),"-b","--factory-startup","--disable-autoexec","--threads","1",p["source"],"--python-exit-code","17","--python",str(C/"blender_point04.py"),"--",k],stdout=f,stderr=subprocess.STDOUT,check=True,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)

