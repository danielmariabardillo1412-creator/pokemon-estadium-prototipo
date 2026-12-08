"""Join focal published/verified records without treating non-neutral telemetry as live PS output."""
import json,hashlib
from pathlib import Path
C=Path(__file__).parent
P=C.parent
r=lambda p:json.loads(p.read_bytes())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
M=r(P/"Stadium03C-0005B/FocalResults.json")
out={}
for dex,view in ((10,3),(11,2)):
 k=f"{dex:03}"
 q=P/"Stadium03C-0005"/f"{k}-TextureTrace.json"
 t=r(q)[view]
 c=P/"Stadium03C-0005D"/f"PointCPU-{k}.json"
 old=r(c)
 m=next(v for v in M if v["dex"]==dex)["rows"][old["sample"]]
 s=next(v for v in t["points"] if [v["x"],v["y"],v["sample"]]==old["pixel"]+[old["sample"]])
 emit={key:s[key] for key in ("material","program","dx","blender","dx_uv","blender_uv","ddx_norm","ddy_norm","effective_clamped_lod","mip_count","sample_level_0","sample_grad","dx_uv_prediction","blender_uv_prediction")}
 emit["triangle_from_separate_pass_not_certified"]=s["triangle"]
 emit["attribution"]="Separate pass, not established for new control. Predictions give the sampled texture, not the shader's surviving output."
 q2=P/"Stadium03C-0005D"/f"Focal-{k}.json"
 b=r(q2)
 witness=dict(pixel=old["pixel"],xy=old["exact_sample_xy"],sample=old["sample"],texture_trace=emit,trace_pin=sha(q),projected_draws=old["draws"],projected_pin=sha(c),historical_tuple_by_pass={p:v[0] for p,v in b["variants"].items()},historical_pin=sha(q2),mrt_other_shader=m)
 f=C/f"Blender-Point-{k}.json"
 if f.exists():
  row=r(f)["samples"][old["sample"]]
  if row["hit"]:row["hit"].pop("corner_positions_source",None)
  witness["blender_direct_ray"]=row
 f=C/f"{k}-Results.json"
 if f.exists():
  h=next(x for x in r(f) if x["mode"]=="E" and x["config"]=="original")
  witness["full_independent"]={n:h[n] for n in ("series","rgba_resolve","fixed_draw_state","pins")}
 out[k]=witness
(C/"Texture-Witness.json").write_text(json.dumps(out,indent=2))
for k,a in out.items():
 print(k, a["texture_trace"]["material"],a["texture_trace"]["dx"],a["texture_trace"]["blender"],a["texture_trace"]["dx_uv"],a["texture_trace"]["blender_uv"],a["texture_trace"]["effective_clamped_lod"],a["mrt_other_shader"]["witness_matches_previous"])
