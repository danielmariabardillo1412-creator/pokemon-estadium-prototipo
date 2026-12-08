"""Join focal same-draw telemetry to exact source rays; replay only local texture taps."""
import collections, hashlib, json, math, re
from pathlib import Path
import numpy as np
from PIL import Image
C=Path(__file__).parent
read=lambda n:json.loads((C/n).read_bytes())
key=lambda a:(a["x"],a["y"],a["sample"])
def lin(v):
 return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def enc(v):
 v=np.clip(v,0,1)
 return np.where(v<=.0031308,12.92*v,1.055*v**(1/2.4)-.055)
def display(rgb):
 return np.rint(255*enc(rgb)).astype(int)
def taps(a,uv):
 h,w,_=a.shape; xx,yy=np.asarray(uv)*[w,h]-.5
 i,j=math.floor(xx),math.floor(yy); f,g=xx-i,yy-j
 coords=[(i%w,j%h),((i+1)%w,j%h),(i%w,(j+1)%h),((i+1)%w,(j+1)%h)]
 tex=np.array([a[y,x] for x,y in coords],dtype=float)/255
 weights=np.array([(1-f)*(1-g),f*(1-g),(1-f)*g,f*g])
 post=weights@tex; convert=tex.copy();convert[:,:3]=lin(convert[:,:3])
 pre=weights@convert
 return dict(coords=coords,weights=weights.tolist(),rgba8=np.rint(tex*255).astype(int).tolist(),
             linear_texels=convert.tolist(),encoded_filtered=post.tolist(),linear_filtered=pre.tolist())
def rgb_for(t,linear):
 s=np.array(t["linear_filtered" if linear else "encoded_filtered"])
 return display((s[:3] if linear else lin(s[:3]))*s[3]).tolist()
def delta(a,b):
 return max(abs(float(x)-float(y)) for x,y in zip(a,b))
allruns=read("GPU-Results.json"); matches=read("Source-Corner-Matches.json")
out={}
for k in ("010","011"):
 sets=[e for e in allruns if e["species"]==k]
 controls=[{key(q):q for q in t["records"]} for t in sets if not t["instrumented"]]
 probes=[{key(q):q for q in t["records"]} for t in sets if t["instrumented"]]
 assert len(controls)==len(probes)==3
 assert probes[0]==probes[1]==probes[2]
 for m in controls+probes:
  for i,q in m.items():
   assert q["neutral"] and (q["rgba"],q["depth"],q["offset"])==(controls[0][i]["rgba"],controls[0][i]["depth"],controls[0][i]["offset"])
 build=C.parent/"Stadium03C-0005D-Adenda02"/k/("Build"+k)
 metas=re.findall(r'case (\d+):\s+\{\s+BioMap\(0,"([a-f0-9]+)",(\d+),(\d+)',(build/"bio_maps.hpp").read_text())
 rev={v:n for n,v in sets[0]["pins"]["dll"]["original"]["programs"].items()}
 getdraw=lambda a,p:next(x for x in a if x.startswith("[qa-draw]") and f" program={p} " in x)
 inspected={int(i):(name,np.frombuffer((build/"raw"/f"{name}.rgba").read_bytes(),dtype=np.uint8).reshape(int(h),int(w),4)) for i,name,w,h in metas}
 ref=read(f"Blender-Point-{k}.json")
 groups=read(f"Groups-{k}.json")
 rows=[]
 for q,b,m in zip(read("Points.json")[k],ref["samples"],matches[k],strict=True):
  assert key(q)==key(b)
  p=probes[0][key(q)]; d=p["side"]; tri,program,idx,cov=map(int,d["id"])
  assert idx==q["sample"] and cov&(1<<idx)
  n=rev[program]; h=b["hit"]
  hits=m["corner_matches"]
  assert len(hits)==1 and hits[0]["uv_errors"]["flip_v"]<1e-6, hits
  glbuv=np.asarray(hits[0]["raw_glb_uva"])
  mapping=next(a for g in groups[h["material"]].values() for a in g["nodes"].values() if a["type"]=="MAPPING")
  v={x[0]:x[2] for x in mapping["inputs"]}
  assert v["Scale"]==[2,1,1] and v["Rotation"]==[0,0,0] and v["Location"][1:]==[0,0]
  refuv=[1-abs((2*glbuv[0]+v["Location"][0])%2-1),glbuv[1]]
  image,= [z["image"] for z in ref["graphs"][h["material"]]["nodes"] if z["type"]=="TEX_IMAGE"]
  raw=np.asarray(Image.open(C/"Private-Blender-Images"/(image["source_encoded_sha256"]+".img")).convert("RGBA"))
  from_material=next(i for i,s in rev.items() if s==h["material"])
  rname,rtex=inspected[from_material]; samebytes=np.array_equal(raw,rtex)
  gname,gtex=inspected[program]
  g=taps(gtex,d["uv"][:2]); r=taps(raw,refuv)
  srgb_gpu=k=="011"
  predicted=rgb_for(g,srgb_gpu)
  direct=rgb_for(r,True)
  direct_alt=rgb_for(r,False)
  enc_actual=display(np.array(d["material_base"][:3])).tolist()
  id_match= n==h["material"] and tri==hits[0]["triangle"]
  uv_err=delta(d["uv"][:2],refuv)
  if not id_match: code="IDENTITY"
  else: code="UNRESOLVED"
  runtime=next(x for t in sets if t["instrumented"] for x in t["evidence"] if x.startswith("[qa06-srv]") and f"program={program} " in x)
  # GPU taps are a software reconstruction under logged mip0/linear/wrap; shader output is observed separately.
  rows.append(dict(point=q,stage=code,gpu=p,draw=getdraw(sets[1]["evidence"],program),
    srv_sampler=runtime, gpu_triangle=tri,gpu_material=n,blender={i:h[i] for i in ("face","triangle","material","barycentric","uv_sets","object")},
    physical_xy=b["physical_xy"],source_to_glb={i:hits[0][i] for i in ("triangle","geometry_error","uv_errors")},source_UV_effective=refuv,gpu_source_UV_max_error=uv_err,
    images=dict(source=image,source_import_rgba_match=samebytes,source_import_hash=rname,gpu_import_hash=gname),
    gpu_taps_reconstructed=g, blender_taps_at_point_reconstructed=r,
    predicted_gpu_rgb=predicted,direct_point_rgb_linear_filter=direct,direct_point_rgb_encoded_filter=direct_alt,encoded_observed_base=enc_actual,
    direct_point_delta_rgb=delta(p["rgba"][:3],direct), tap_prediction_gpu_delta_rgb=delta(predicted,p["rgba"][:3]), base_to_rt_delta_rgb=delta(enc_actual,p["rgba"][:3])))
 out[k]=dict(camera=ref["camera"],source_sha=ref["source_sha"],replicas_identical=True,rows=rows)
 for a in rows:
  q=a["point"]
  print(k,key(q),q["delta"],a["stage"],a["gpu_material"],a["gpu_triangle"],a["source_to_glb"]["triangle"],"uv%.5g"%a["gpu_source_UV_max_error"],"same",a["images"]["source_import_rgba_match"],"error",a["tap_prediction_gpu_delta_rgb"],a["direct_point_delta_rgb"],a["base_to_rt_delta_rgb"],"edge",not q["interior"])
(C/"Stages.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
