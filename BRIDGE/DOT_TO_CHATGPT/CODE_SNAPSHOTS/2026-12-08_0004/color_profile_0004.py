"""Audit profile schema. A color label alone does not establish sampling order."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Profile:
    encoding:str
    filter_domain:str
    decode_stage:str
    min_mag:str
    wrap_u:str
    wrap_v:str
    lod:str
    alpha:str
    evidence:str

def select(p:Profile):
    values=tuple(vars(p).values())
    if any(v is None or v=="" or v=="UNKNOWN" for v in values):raise ValueError("unverified profile")
    if p.min_mag not in ("LINEAR","POINT") or p.lod!="MIP_0" or p.wrap_u not in ("REPEAT","CLAMP") or p.wrap_v not in ("REPEAT","CLAMP"):
        raise ValueError("unsupported sampler policy")
    if p.alpha not in ("STRAIGHT","OPAQUE"):
        raise ValueError("untested alpha semantics")
    x=(p.encoding,p.filter_domain,p.decode_stage)
    if x==("SRGB","LINEAR","BEFORE_FILTER"):return 29,"NONE"
    if x==("SRGB","ENCODED","AFTER_FILTER"):return 28,"SRGB_AFTER"
    if x==("LINEAR","LINEAR","NONE"):return 28,"NONE"
    raise ValueError("contradictory transfer")

def image_metadata(entry):
    """Sidecar labels prove declared color and sampler intent, not the filtering domain."""
    return dict(encoding={"sRGB":"SRGB","Non-Color":"LINEAR","Linear Rec.709":"LINEAR"}.get(entry.get("color_space"),"UNKNOWN"),
        filter_domain="UNKNOWN",decode_stage="UNKNOWN",
        min_mag={"Linear":"LINEAR","Closest":"POINT"}.get(entry.get("interpolation"),"UNKNOWN"),
        wrap_u={"REPEAT":"REPEAT","EXTEND":"CLAMP"}.get(entry.get("extension"),"UNKNOWN"),
        wrap_v={"REPEAT":"REPEAT","EXTEND":"CLAMP"}.get(entry.get("extension"),"UNKNOWN"),
        lod="MIP_0",alpha="UNKNOWN",evidence="authoring sidecar labels and observed single-mip audit view; domain and alpha mode not certified")
