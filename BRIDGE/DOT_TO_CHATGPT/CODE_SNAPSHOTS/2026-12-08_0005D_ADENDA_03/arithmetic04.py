"""Numerical comparison of prior reconstruction hypothesis to new per-index loads."""
import json
from pathlib import Path
C=Path(__file__).parent
read=lambda p:json.loads(p.read_bytes())
R=read(C/"010-Results.json"); L=read(C.parent/"Stadium03C-0004/FixtureEvidence.json")["lut_for_sweep"]
def lane(cfg):
 return next(a for a in R if a["mode"]=="E" and a["config"]==cfg and a["rep"]==0)["series"]["independent"]["samples"]
sel=[("keep:98,111",0),("keep:98,112",1),("keep:98,111",2),("keep:98,111",3)]
r=[lane(a)[i] for a,i in sel]
aver=[L[sum(a["rgba"][c] for a in r)] for c in range(4)]
m=lane("keep:98,111,112")
assert len({tuple(a["depth"] for a in subset) for subset in (r,m)})==1
o=dict(model="010",reconstructed=r,configuration=[a for a,_ in sel],reconstructed_resolve=aver,real_subset=m,
       matches_subset_each_color=all(aver==a["rgba"] for a in m),real_full=lane("original"),limitation="Equality of numbers, not evidence that these primitive calls are equivalent at the PS or OM.")
(C/"Arithmetic-Witness.json").write_text(json.dumps(o,indent=2))
print(aver,o["matches_subset_each_color"])
