"""Focal Adenda07 software coverage and draw attribution from immutable inputs."""
import hashlib,json,re,struct,sys
from pathlib import Path
import numpy as np
C=Path(__file__).parent
P=C.parent.parent
H=P/"Stadium03C-0005D-Adenda06"
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=read(H/"Results-By-Sample.json")
pins=read(H/"GPU-Results.json")
target={"010":(395,124,2),"011":(547,437,0)}
def orient(a,b,c):return float((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
def cover(p,q):
 area=orient(*p)
 if area==0:return [],[],False,None
 sign=np.sign(area)
 xy=[(1,2),(2,0),(0,1)]
 e=[orient(p[a],p[b],q)*sign for a,b in xy]
 tl=[]
 for a,b in xy:
  if sign<0:a,b=b,a
  d=p[b]-p[a]
  tl.append(bool(d[1]<0 or (d[1]==0 and d[0]>0)))
 return e,tl,all(z>0 or z==0 and t for z,t in zip(e,tl)),np.array(e)/abs(area)
def accessor(g,data,i):
 a=g["accessors"][i]; v=g["bufferViews"][a["bufferView"]]
 assert not a.get("sparse") and v.get("buffer",0)==0
 t=np.dtype({5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}[a["componentType"]])
 w={"SCALAR":1,"VEC3":3,"VEC2":2}[a["type"]]
 return np.ndarray((a["count"],w),dtype=t,buffer=data,offset=v.get("byteOffset",0)+a.get("byteOffset",0),strides=(v.get("byteStride",t.itemsize*w),t.itemsize))
def main():
 out={}; private={}
 for k,(x,y,si) in target.items():
  rr=prior[k]["rows"][0]
  assert (rr["point"]["x"],rr["point"]["y"],rr["point"]["sample"])==(x,y,si)
  q=np.asarray(rr["physical_xy"])
  assert np.all(q==np.array([x+.5,y+.5])+rr["gpu"]["offset"])
  rec=next(t for t in pins if t["species"]==k and t["instrumented"] and t["rep"]==0)
  log=H/f"{k}-MRT-0"/"scene.log"; assert sha(log)==rec["pins"]["log_sha"]
  lines=log.read_text().splitlines(); full="\n".join(lines)
  root=read(P/"Stadium-Auditoria-Origen/Entradas.json")[k]
  glb=Path(root["glb"]); assert sha(glb)==rec["pins"]["dll"]["original"]["glb"]
  buf=glb.read_bytes(); n=struct.unpack_from("<I",buf,12)[0]; g=json.loads(buf[20:20+n]); data=buf[28+n:]
  matmap={k:v for v,k in rec["pins"]["dll"]["original"]["programs"].items()}
  rx=r"\[qa-draw\] dex=\d+ tick=\d+ node=(\d+) mesh=(\d+) primitive=(\d+) material=(\d+) program=(\d+) count=(\d+) indexed=1"
  fit=re.search(r"stock_origin=([^,]+),([^,]+),([^ ]+) stock_scale=([^ ]+)",full)
  pivot=np.array(list(map(float,fit.groups()[:3]))); scale=float(fit[4])
  draws=[]
  pts={}
  for order,(node,mesh,primitive,mat,program,count) in enumerate(map(lambda m:map(int,m),re.findall(rx,full))):
   p=g["meshes"][mesh]["primitives"][primitive]; matname=matmap[program]
   m=re.search(rf"^\[qa-bound\] tick=\d+ node={node} mesh={mesh} primitive={primitive} viewport=(\S+) scissor=(\S+) (.*)$",full,re.M)
   st=re.search(rf"^\[qa-state\] tick=\d+ node={node} mesh={mesh} primitive={primitive} (.*)$",full,re.M)[1]
   assert m[1]=="0,0,900,650,0,1" and m[2]=="0,0,900,650" and st.startswith("mode=0") and "depth=1,1,4" in st and "cull=1" in st
   matrix=np.fromstring(m[3],sep=" ").reshape(4,4)
   indices=accessor(g,data,p["indices"]).reshape(-1,3)
   assert indices.size==count and p.get("mode",4)==4
   vi=accessor(g,data,p["attributes"]["POSITION"]).astype(float)
   clip=np.c_[(vi-pivot)*scale,np.ones(len(vi))]@matrix
   clip[:,2]=0.5*(clip[:,2]+clip[:,3])
   ndc=clip[:,:3]/clip[:,3:]
   screen=np.stack(((ndc[:,0]+1)*450,(1-ndc[:,1])*325),axis=-1)
   snap=np.rint(screen*256)/256
   candidate={t for material,t in [(rr["gpu_material"],rr["gpu_triangle"]),(rr["blender"]["material"],rr["source_to_glb"]["triangle"])] if material==matname}
   chunk=[]
   for i,t in enumerate(indices):
    pc=screen[t]; e0,tl0,f0,b0=cover(pc,q); es,tls,fs,bs=cover(snap[t],q)
    if not(f0 or fs or i in candidate):continue
    z=float(b0@ndc[t,2]) if b0 is not None else None
    zs=float(bs@ndc[t,2]) if bs is not None else None
    row=dict(triangle_local=i,triplet_local=t.tolist(),draw_order=order,edge_unsnapped=e0,edge_diff_24_8=es,
     top_left=tls,inside_float=f0,inside_24_8=fs,bary_unsnapped=b0.tolist() if b0 is not None else None,
     reflected_clip_inside=bool(np.all(clip[t,3]>0) and np.all(abs(ndc[t,:2])<=1) and np.all((ndc[t,2]>=0)&(ndc[t,2]<=1))),
     depth_unsnapped=z,depth_24_8=zs,d32_float=np.float32(z).item() if z is not None else None,d32_24_8=np.float32(zs).item() if zs is not None else None,
     focus_candidate=i in candidate)
    chunk.append(row)
    if i in candidate:
     key=f"{matname}:{i}";pts[key]=dict(corners=vi[t].tolist(),clip_cpu=clip[t].tolist(),viewport_cpu=pc.tolist(),viewport_snapped_cpu=snap[t].tolist())
   # Local readback of true buffer is separate; this hash describes only predicted R32 uploader bytes.
   draws.append(dict(order=order,node=node,mesh=mesh,primitive=primitive,material=matname,program=program,index_count=count,
    index_accessor=p["indices"],state=st,shader_matrix=matrix.tolist(),index_cpu_expanded_sha256=hashlib.sha256(indices.astype("<u4").tobytes()).hexdigest(),hits=chunk))
  out[k]=dict(physical_xy=q.tolist(),sample=si,pixel=[x,y],gpu=rr["gpu"],draws=draws,source_data_sha256=sha(glb),
   classification="UNRESOLVED",model="CPU reconstructed clip coordinates from logged constants and inferred rest pose; D3D 8-bit snapping spec, not hardware clip capture")
  private[k]=pts
  for d in draws:
   for t in d["hits"]:print(k,d["material"],t["triangle_local"],t["inside_float"],t["inside_24_8"],t["d32_float"],t["d32_24_8"],"candidate" if t["focus_candidate"] else "")
 (C/"A-Coverage.json").write_text(json.dumps(out,indent=2)+"\n")
 (C/"A-Private-Coordinates.json").write_text(json.dumps(private,indent=2)+"\n")

if __name__=="__main__":main()
