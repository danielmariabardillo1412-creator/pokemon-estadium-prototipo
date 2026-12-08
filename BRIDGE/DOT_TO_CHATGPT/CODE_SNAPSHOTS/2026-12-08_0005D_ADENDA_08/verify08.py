"""Compare committed bytes and independently verify the focal decision."""
import concurrent.futures,hashlib,json,struct,subprocess,sys,urllib.request
from pathlib import Path
w=Path(sys.argv[1])
slug="2026-12-08_0005D_ADENDA_08"
p=Path(f"BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/{slug}/MANIFEST.json")
r=Path(f"BRIDGE/DOT_TO_CHATGPT/LOGS/{slug}/Results.json")
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(w/p).read_bytes()
files={**json.loads(raw)["files"],p.as_posix():dict(sha256=sha(raw),bytes=len(raw))}
git=lambda *a:subprocess.check_output(["git","-C",str(w),*a])
cmd=sys.argv[2]
if cmd=="stage":
 subprocess.run(["git","-C",str(w),"-c","core.autocrlf=false","add","--",*files],check=True)
 assert set(git("diff","--cached","--name-only").decode().splitlines())==set(files)
 get=lambda n:git("show",":"+n)
elif cmd in ("remote","historical"):
 commit=sys.argv[3]
 root="https://raw.githubusercontent.com/danielmariabardillo1412-creator/pokemon-estadium-prototipo/"
 if cmd=="remote":assert git("ls-remote","origin","refs/heads/main").decode().split()[0]==commit
 def get(n):
    with urllib.request.urlopen(root+commit+"/"+n,timeout=22) as f:return f.read()
else: raise ValueError(cmd)
def test(z):
 n,a=z; b=get(n)
 assert len(b)==a["bytes"] and sha(b)==a["sha256"] and (w/n).read_bytes()==b,n
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:list(ex.map(test,files.items()))
x=json.loads((w/r).read_bytes()); runs=x["replicas"]
assert [q["rep"] for q in runs]==[0,1,2]
for q in runs:
 ram,vram,load=q["guard"]
 assert ram>=2406400 and vram>=1400 and load<35
 assert q["A1"]==runs[0]["A1"] and q["A2"]==runs[0]["A2"]
 for a2 in q["A2"]:
    fields=("same_Ad07_RGBA8","same_Ad07_D32","same_Ad07_ID_and_coverage","same_Ad07_pattern","A1_winner_matches_D32","A1_winner_matches_XY","A1_winner_matches_coverage")
    assert all(a2[f] for f in fields)
 focal=[v for v in q["A1"] if v["sample"]==0 and v["covered"]]
 tied=[v for v in focal if v["pre_float32"]==min(a["pre_float32"] for a in focal)]
 assert [v["id"] for v in tied]==[1902,2531] and all(v["xy"]==[547.375,437.125] for v in tied)
 for v in tied:
    assert v["pre_hex"]==v["expected_D32_hex"]==q["A2"][0]["D32_hex"]==f'0x{struct.unpack("<I",struct.pack("<f",v["pre_float32"]))[0]:08x}'
 assert q["A2"][0]["identity"]==[2531,1,0,3]
 assert q["mapping"]["1902"]["triplet"]==[1310,1311,1210] and q["mapping"]["2531"]["triplet"]==[1775,1310,1210]
 assert 'depth=1,1,4' in q["draws"]["original_states"][0]
assert x["classification"]=="DEPTH_TIE_CONFIRMED"
print(len(files),"files verified; independently classified:",x["classification"])
