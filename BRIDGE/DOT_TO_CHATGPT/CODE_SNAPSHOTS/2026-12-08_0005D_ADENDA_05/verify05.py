import hashlib,json,sys
from itertools import product
from pathlib import Path
w=Path(sys.argv[1]); b=Path("BRIDGE/DOT_TO_CHATGPT")
n="2026-12-08_0005D_ADENDA_05"; p=w/b/"LOGS"/n
r=lambda f:json.loads(f.read_bytes())
m=r(w/b/"CODE_SNAPSHOTS"/n/"MANIFEST.json")
for file,q in m["files"].items():
 raw=(w/file).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==q["sha256"] and len(raw)==q["bytes"],file
c=r(p/"Capabilities.json");assert c["compatible"]
for dev in ("nvidia","warp"):
 x=c[dev]
 assert x["device"][0][1:]==[0,45056]
 assert all(z[1]==0 for t in ("texture","rtv","dsv","srv") for z in x[t])
 assert all(any(z==[fmt,0,1] for z in x["quality4"]) for fmt in (20,28))
a=r(p/"Warp-Results.json"); assert len(a)==12 and {(z["species"],z["rep"],z["color_srv"]) for z in a}==set(product(("010","011"),range(3),(False,True)))
assert all(z["positions_match"] and z["lut"]==z["resolve"] for z in a)
o=r(p/"Adapter-Comparison.json")
for k, z in o.items():
 assert z["warp_rt"]==z["warp_rt_srv"] and z["nvidia_rt"]!=z["nvidia_rt_srv"]
b=r(p/"Views-Metrics.json")
assert all(z["repetitions"]==3 and sum(s["depth_changed"]+s["coverage_changed"] for s in z["samples"])==0 for z in b.values())
assert len(r(p/"Views-Receipts.json"))==6 and len(r(p/"Nvidia-Fixed-010.json"))==3
print(len(m["files"]),"hashes, 12 WARP trials, 6 view trials and 3 fixed-index NVIDIA controls verified")
