"""Map native Blender hits to fitted GLB candidates by all three ordered corners."""
import struct,itertools,json,sys
from pathlib import Path
import numpy as np
from run_a04 import P,read,sha
C=Path(__file__).parent
from run_audit_0003 import local_asset,OLD,NAMES
out={}
for d in (10,11):
 k=f"{d:03}"
 B=read(C/f"Blender-Point-{k}.json")
 q0=read(P/"Stadium03C-0005D"/f"Focal-{k}.json")
 baseline=read(OLD/NAMES[d]/"FitDrawEvidence.json")
 glb,_,_=local_asset(d,baseline)
 assert sha(glb)==q0["range_pins"]["glb"]
 orig=P/"Stadium03C-0005D-Adenda02"/k
 key=__import__("hashlib").sha256(b"original").hexdigest()[:16]
 v=next(v for v in read(orig/f"Run-{key}-0/{k}-coverage/Receipt.json")["views"] if v["label"]==q0["label"])
 b=glb.read_bytes();n=struct.unpack_from("<I",b,12)[0];g=json.loads(b[20:20+n]);data=b[28+n:]
 def acc(i):
  a=g["accessors"][i]; v=g["bufferViews"][a["bufferView"]]
  diff=np.dtype({5125:"<u4",5123:"<u2",5121:"u1",5126:"<f4"}[a["componentType"]])
  width={"SCALAR":1,"VEC2":2,"VEC3":3}[a["type"]]
  return np.ndarray((a["count"],width),dtype=diff,buffer=data,offset=v.get("byteOffset",0)+a.get("byteOffset",0),strides=(v.get("byteStride",diff.itemsize*width),diff.itemsize))
 slots={}
 for e in v["expected"]:
  p=g["meshes"][e["mesh"]]["primitives"][e["primitive"]]
  ix=acc(p["indices"]).reshape(-1,3)
  slots[e["material_name"]]=(ix,acc(p["attributes"]["POSITION"])[ix],acc(p["attributes"]["TEXCOORD_0"])[ix],e["program"])
 out[k]=[]
 for r in B["samples"]:
  h=r["hit"];ix,xyz,uv,program=slots[h["material"]]
  p=np.asarray(h["corner_positions_source"])[:,[0,2,1]]*[1,1,-1]
  pos=[]
  for perm in itertools.permutations(range(3)):
   err=np.max(abs(xyz[:,perm,:]-p),axis=(1,2))
   uvs=np.asarray(next(iter(h["uv_sets"].values()))[1],dtype=float)
   for tri in np.flatnonzero(err<1e-5):
    u=uv[tri,list(perm),:]
    transforms={"identity":uvs,"flip_v":uvs*[1,-1]+[0,1],"invert_v":uvs*[1,-1]}
    pos.append(dict(triangle=int(tri),geometry_error=float(err[tri]),corner_match=list(perm),uv_errors={q:float(np.max(abs(t-u))) for q,t in transforms.items()},raw_glb_uva=(np.asarray(h["barycentric"])@u).tolist()))
  out[k].append(dict(sample=r["sample"],scene_face=h["face"],material=h["material"],program=program,corner_matches=pos))
(C/"Source-Corner-Matches.json").write_text(json.dumps(out,indent=2))
for k,rows in out.items():print(k,[(i["sample"],i["scene_face"],[(a["triangle"],a["geometry_error"],min(a["uv_errors"].values())) for a in i["corner_matches"]]) for i in rows])
