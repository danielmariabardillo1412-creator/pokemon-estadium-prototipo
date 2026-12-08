"""Classify against Blender's measured fixed-UV Base Color, never the older image mean."""
import collections,json
from pathlib import Path
C=Path(__file__).parent
read=lambda n:json.loads((C/n).read_bytes())
def srgb(a):return round(255*(12.92*a if a<.0031308 else 1.055*a**(1/2.4)-.055))
def rgb(q):return [srgb(a) for a in q["base_linear"][:3]]
def diff(a,b):return max(abs(x-y) for x,y in zip(a,b))
def key(q):return(q["x"],q["y"],q["sample"])
out=read("Stages.json")
for k,ss in out.items():
 blender=read(f"Blender-Actual-{k}.json")
 m={(key(q),q["mode"]):q for q in blender["results"]}
 for r in ss["rows"]:
  point=key(r["point"]); g=r["gpu"]["rgba"][:3]; b=m[(point,"SOURCE_RAY")]
  c=rgb(b); f=m.get((point,"FIXED_GPU_UV")); fixed=rgb(f) if f else None
  r["blender_source_base"]=b;r["blender_source_rgb"]=c
  r["blender_fixed_gpu_uv_base"]=f;r["blender_fixed_gpu_uv_rgb"]=fixed
  r["exact_ray_delta_rgb"]=diff(g,c);r["fixed_uv_delta_rgb"]=diff(g,fixed) if f else None
  r["uv_only_delta_rgb"]=diff(c,fixed) if f else None
  if r["stage"]=="IDENTITY":
   r["reason"]="Different winning triangle; unique source-to-GLB mapping by three corners. No claim about the cause of the raster/depth choice."
  elif r["exact_ray_delta_rgb"]<=2:
   r["reason"]="Not reproduced above 2/255 against the equivalent direct ray; historical six-ray image is not the equivalent reference."
  else:
   test=r["gpu_taps_reconstructed"]; alt=[round(v*255) for v in test["encoded_filtered"][:3]]
   assert k=="011" and r["gpu_material"]=="Eye" and r["images"]["source_import_rgba_match"]
   assert test["encoded_filtered"][3]==1 and diff(alt,fixed)<=1 and r["tap_prediction_gpu_delta_rgb"]<=1 and r["fixed_uv_delta_rgb"]>2
   r["first_stage_same_uv_control"]="COLORSPACE"
   r["stage"]="UV" if r["uv_only_delta_rgb"]>2 else "COLORSPACE"
   r["reason"]="Fixed GPU UV: DX11 sRGB view linearizes texels before linear filtering; measured Blender matches encoded bilinear first. First UV stage recorded only where its independently measured effect exceeds 2/255."
 print(k,dict(collections.Counter(r["stage"] for r in ss["rows"])))
(C/"Results-By-Sample.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
