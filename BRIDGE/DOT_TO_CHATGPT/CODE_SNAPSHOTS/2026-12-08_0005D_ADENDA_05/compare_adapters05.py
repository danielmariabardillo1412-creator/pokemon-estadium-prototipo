import json
from itertools import product
from pathlib import Path
C=Path(__file__).parent
P=C.parent
r=lambda p:json.loads(p.read_bytes())
w=r(C/"Warp-Results.json"); cap=r(C/"Capabilities.json"); m=r(C/"Views-Metrics.json")
assert cap["compatible"] and len(w)==12 and all(x["positions_match"] and x["resolve"]==x["lut"] for x in w)
assert {(x["species"],x["color_srv"],x["rep"]) for x in w}==set(product(("010","011"),(False,True),range(3)))
d={}
for k in ("010","011"):
 a=r(P/"Stadium03C-0005D-Adenda04"/f"{k}-Results.json")
 b=r(C/"Nvidia-Fixed-010.json") if k=="010" else r(P/"Stadium03C-0005D-Adenda04"/"Flags-011-Results.json")
 h=[x for x in a if x["mode"]=="E" and x["config"]=="original"]
 v=b if k=="010" else [x for x in b if x["mode"]=="E" and x["config"]=="original"]
 def extract(x):
  if "samples" in x:return dict(samples=x["samples"],resolve=x["resolve"])
  return dict(samples=x["series"]["independent"]["samples"],resolve=x["rgba_resolve"])
 g=[h,v,[x for x in w if x["species"]==k and not x["color_srv"]],[x for x in w if x["species"]==k and x["color_srv"]]]
 d[k]={}
 for n, rows in zip(("nvidia_rt","nvidia_rt_srv","warp_rt","warp_rt_srv"),g):
  assert len(rows)==3 and [extract(x) for x in rows]==[extract(rows[0])]*3
  d[k][n]=extract(rows[0])
  print(k,n,[v["rgba"] for v in d[k][n]["samples"]],d[k][n]["resolve"])
 assert d[k]["warp_rt"]==d[k]["warp_rt_srv"] and d[k]["nvidia_rt"]!=d[k]["nvidia_rt_srv"]
(C/"Adapter-Comparison.json").write_text(json.dumps(d,indent=2))
for k,z in m.items():
 print(k,[(s["coverage_iou_experimental"],s["became_gt2"],s["recovered_le2"]) for s in z["samples"]],z["resolve_before"]["within2"],z["resolve_after"]["within2"],z["resolves_vs_own_lut_differing_pixels"])
 print("residual", [(o["x"],o["y"],o["sample"],o["remaining"],o["patch_3x3_full_coverage"]) for o in z["high_residual_samples"]])
