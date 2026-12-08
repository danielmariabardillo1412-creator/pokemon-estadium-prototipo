import json
from pathlib import Path
C=Path(__file__).parent
B=C.parent/"Stadium03C-0005D-Adenda05"
a=json.loads((B/"Views-Metrics.json").read_bytes())
z={k:[dict(x=x["x"],y=x["y"],sample=x["sample"],old=x["prior"],delta=x["remaining"],dx=x["after"],ref=x["blender"],depth=x["depth"],opaque=x["all_samples_opaque"],interior=x["patch_3x3_full_coverage"]) for x in a[k]["high_residual_samples"]] for k in ("010","011")}
main={"010":[(395,124,2),(379,166,3),(449,190,1)],"011":[(547,437,0),(322,290,1),(321,269,0),(333,278,0)]}
for k,v in z.items():
 v.sort(key=lambda t:(0 if (t["x"],t["y"],t["sample"]) in main[k] else 1, -t["delta"]))
(C/"Points.json").write_text(json.dumps(z,indent=2))
