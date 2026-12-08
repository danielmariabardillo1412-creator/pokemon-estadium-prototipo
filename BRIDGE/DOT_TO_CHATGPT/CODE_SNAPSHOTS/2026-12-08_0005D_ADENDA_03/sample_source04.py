"""Focal texture taps at the mapped Blender ray; distinct from shader output."""
import json,sys
from pathlib import Path
import numpy as np
from run_a04 import C,P,read,sha
sys.path.insert(0,str(P/"Stadium03C-0005"))
from join_texture_trace_0005 import calc
matches=read(C/"Source-Corner-Matches.json")
out={}
for d,sid in ((10,3),(11,2)):
 k=f"{d:03}"
 q=read(P/"Stadium03C-0005D"/f"PointCPU-{k}.json")
 m=matches[k][sid]
 assert len(m["corner_matches"])==1
 a=m["corner_matches"][0]
 src=next(s for s in q["draws"] if s["program"]==m["program"])
 head=P/"Stadium03C-0005D"/f"Range-{k}/Build{k}"
 import re
 tex=re.search(rf'case {m["program"]}: \{{\s*BioMap\(0,"([a-f0-9]{{64}})",(\d+),(\d+),1,0,0\);',(head/"bio_maps.hpp").read_text())
 assert tex[1]==src["atlas_sha"]
 f=head/"raw"/(tex[1]+".rgba");assert sha(f)==tex[1]
 ar=np.memmap(f,mode="r",dtype=np.uint8,shape=(int(tex[3]),int(tex[2]),4))
 u,v=a["raw_glb_uva"]
 uv=[1-abs((u*2+(1.5 if k=="011" else 0))%2-1),v]
 gpu_input=next(t for t in src["candidates"] if t["tri"]==a["triangle"])
 out[k]=dict(match=m,position_xy=q["exact_sample_xy"],sample=sid,uv_effective_blender_ray=uv,
      uv_projected_glb=gpu_input["sample_uv"],uv_abs_diff=[abs(x-y) for x,y in zip(uv,gpu_input["sample_uv"])],
      texture_sha256=tex[1],size=[int(tex[2]),int(tex[3])],srv_sampler=src["sampler"],
      texture_only_blender_ray=calc(ar,np.asarray(uv)),texture_only_projected_glb=gpu_input["cpu_point_calc"],
      warning="Canonical audit atlas sampled at CPU inputs. Exact live texture binding and readback must be attributed to the same neutral PS invocation.")
(C/"Source-Taps.json").write_text(json.dumps(out,indent=2))
for k,a in out.items():print(k,a["uv_abs_diff"],a["texture_only_blender_ray"]["interpolate_before_decode"],a["texture_only_projected_glb"]["interpolate_before_decode"])
