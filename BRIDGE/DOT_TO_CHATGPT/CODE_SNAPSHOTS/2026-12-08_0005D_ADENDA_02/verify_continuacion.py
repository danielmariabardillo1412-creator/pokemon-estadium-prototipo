"""Verify continuation hashes and independent focal repeats; no private assets."""
import hashlib, json, sys
from pathlib import Path
w=Path(sys.argv[1])
d=Path("BRIDGE/DOT_TO_CHATGPT")
n="2026-12-08_0005D_ADENDA_02"
p=d/"LOGS"/n
manifest=json.loads((w/d/"CODE_SNAPSHOTS"/n/"MANIFEST_CONTINUACION.json").read_bytes())
for name,q in manifest["files"].items():
    raw=(w/name).read_bytes()
    assert len(raw)==q["bytes"] and hashlib.sha256(raw).hexdigest()==q["sha256"],name
old=json.loads((w/p/"011-Evidence.json").read_bytes())
z=json.loads((w/p/"011-Continuacion.json").read_bytes())
assert z["species"]=="011" and z["minimum"]["one_minimal"] is True
key=lambda e:(e["config_sha256"],e["repetition"])
existing={key(e):e for e in old["runs"]}
added={key(e):e for e in z["runs_new"]}
assert not (existing.keys()&added.keys())
index=existing|added
want=[211,219,197,255,0.9956979155540466,255]
for a in added.values():
    assert a["species"]=="011" and a["yaw_deg"]==135
    assert a["pixel"]==[322,288] and a["sample_index"]==2
    assert a["sample_position_px"]==[322.125,288.625]
    assert sorted(a["retained"]+a["excluded"])==list(range(346))
    assert a["matches_full"]==(a["tuple"]==want)
    for b in a["buffers"]:
        assert [int(b[k]) for k in ("calls","side","first","count","base","offset","format")]==[1,0,0,1038,0,0,42]
        assert b["distinct_handle"]==(a["config"]!="original")
m=z["minimum"]
keep=set(m["retained"])
groups={}
for a in m["critical"]:
    assert index[key(a)]==a
    mask=frozenset(a["retained"])
    groups.setdefault(mask,[]).append(a)
    assert a["matches_full"]==(mask==keep)
assert set(groups)=={frozenset(keep),*(frozenset(keep-{i}) for i in keep)}
assert all(len({v["repetition"] for v in group})>=3 for group in groups.values())
assert list(sorted(keep))==[a["triangle"] for a in z["critical_triplets"]]
assert all(a["resolve"]==a["lut_resolve"] for a in z["critical_samples"])
assert len(z["full_pixel"])==3 and all(len(g)==3 for g in z["full_pixel"].values())
assert all(x==z["full_pixel"]["original"][0] for g in z["full_pixel"].values() for x in g)
print(len(added),"new executions; focal 1-minimal set:",sorted(keep))

