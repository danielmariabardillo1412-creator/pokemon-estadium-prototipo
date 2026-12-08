"""Verify allowlisted publication and reproduce checks without source assets."""
import hashlib,json,sys
from itertools import product
from pathlib import Path
w=Path(sys.argv[1])
d=Path("BRIDGE/DOT_TO_CHATGPT")
n="2026-12-08_0005D_ADENDA_03"
p=w/d/"LOGS"/n
read=lambda p:json.loads(p.read_bytes())
man=read(w/d/"CODE_SNAPSHOTS"/n/"MANIFEST.json")
for f,a in man["files"].items():
 b=(w/f).read_bytes()
 assert hashlib.sha256(b).hexdigest()==a["sha256"] and len(b)==a["bytes"],f
f=read(p/"FixtureResults.json")
assert all({(e["mode"],e["rep"]) for e in f if e["scene"]=="indexed" and e["adapter"]=="hardware"}==set(product("ABCDES",range(3))) for _ in [0])
assert all(all(z["matches_known"].values()) and z["resolve"]==z["expected_lut"] for e in f for z in e["rows"])
rowcount=sum(len(z["series"])*4 for e in f for z in e["rows"])
print("Synthetic 4x sample tuples certified:",rowcount)
for sp,flags,modes,pixel in [
 ("010",["keep:98,111,112","original","keep:98,111","keep:98,112","keep:111,112"],"ABCDES",[430,396]),
 ("011",["keep:27,28,29,64,65,148,167,168,172","original"],"ACE",[322,288])]:
 path=p/f"{sp}-Results.json"
 if not path.exists():print(sp,"pending");continue
 r=read(path)
 if man["complete_matrix"][sp]:
  assert len(r)==len(flags)*len(modes)*3 and {(a["config"],a["mode"],a["rep"]) for a in r}==set(product(flags,modes,range(3)))
 assert all(a["species"]==sp and a["pixel"]==pixel for a in r)
 for a in r:
  if a["mode"]=="C":assert a["matches_historical"]["historical"] and not a["diff"]
  for lane in a["series"].values():
   assert len(lane["samples"])==4
   assert lane["resolve_lut"]==a["rgba_resolve"]
 print(sp,len(r),"controlled executions,",sum(not all(a["matches_historical"].values()) for a in r),"runs differ from historical per-sample records")
if (p/"Direct-Results.json").exists():
 r=read(p/"Direct-Results.json")
 assert len(r)==6 and all(q["species"]=="010" and "direct" in q["series"] for q in r)
 assert all(len(q["series"]["direct"]["samples"])==4 for q in r)
if (p/"OM-Results.json").exists():
 r=read(p/"OM-Results.json")
 assert len(r)==15 and all(q["neutral"] for q in r if q["q"]=="all")
 assert len({q["shader_runtime_sha256"] for q in r})==1
 print("OM isolated sample rows",[(q["q"],q["retained_equal"],q["mask_held"]) for q in r if q["q"]!="all" and q["rep"]==0])
for name in ("OM-Results-Full","FixtureUV-Results","Flags-010-Results","Flags-011-Results"):
 q=p/(name+".json")
 if not q.exists():continue
 t=read(q)
 if name=="FixtureUV-Results":
  assert len(t)==3 and all(all(s["matches_known"].values()) and s["resolve"]==s["expected_lut"] for j in t for s in j["rows"])
 elif name=="OM-Results-Full":
  assert len(t)==15 and all(a["neutral"] for a in t if a["q"]=="all") and len({a["shader_runtime_sha256"] for a in t})==1
  assert all(a["mask_held"] for a in t if a["q"]!="all")
 else:
  assert len(t)==(18 if name=="Flags-010-Results" else 12)
  assert all(all(x["resolve_lut"]==a["rgba_resolve"] for x in a["series"].values()) for a in t)
 print(name,len(t))
print(len(man["files"]),"files verified")
