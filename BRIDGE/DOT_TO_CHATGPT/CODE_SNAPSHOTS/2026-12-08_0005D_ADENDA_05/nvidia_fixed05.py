import json
from run05 import run,C
r=[run(10,"nvidia",True,i) for i in range(3)]
(C/"Nvidia-Fixed-010.json").write_text(json.dumps(r,indent=2))
