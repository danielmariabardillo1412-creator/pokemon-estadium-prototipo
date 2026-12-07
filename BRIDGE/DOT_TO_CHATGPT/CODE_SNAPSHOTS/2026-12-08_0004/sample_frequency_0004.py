"""Isolated ablation: evaluate the same shader at each hardware sample."""
from pathlib import Path
import os,json,shutil,sys
W=Path(__file__).parent
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path.insert(0,str(B))
import instrument_0003 as base
from instrument_0003 import one,read
from color_profile_0004 import Profile,select

def per_sample(s):
    s=one(s,'?"PS_AuditId":"PS"),"ps_4_0")','?"PS_AuditId":"PS_QA_Sample"),"ps_5_0")')
    # Explicit interpolation location, not merely SV_SampleIndex forcing invocation.
    marker=" return PS(o,front);\n}"
    # Append before the common centroid function, outside any C++ preprocessor split.
    entry="float4 PS_Centroid"
    bridge="""struct SampleInput {float4 p:SV_Position; sample float2 uv0:TEXCOORD0; sample float2 uv1:TEXCOORD1;
 sample float3 xyz:TEXCOORD2; sample float3 n:NORMAL; sample float4 t:TEXCOORD4; sample float4 color:COLOR0;};
float4 PS_QA_Sample(SampleInput i,bool front:SV_IsFrontFace,uint sid:SV_SampleIndex):SV_Target {
 Out o; o.p=i.p; o.uv0=EvaluateAttributeAtSample(i.uv0,sid); o.uv1=EvaluateAttributeAtSample(i.uv1,sid); o.xyz=i.xyz; o.n=i.n; o.t=i.t; o.color=i.color;
 return PS(o,front);
}
"""
    return one(s,entry,bridge+entry)

def shader_profile(text):
    spec=Profile("SRGB","ENCODED","AFTER_FILTER","LINEAR","REPEAT","REPEAT","MIP_0","OPAQUE",
        "explicit isolated binding profile, evidence 0003 EXR/CPU and 0004 texture fixture")
    if select(spec)!=(28,"SRGB_AFTER"):raise ValueError("unapproved audit profile")
    if text.count("baseTex.Sample(baseSampler,")!=6:raise ValueError("unverified graph")
    text=text.replace("baseTex.Sample(baseSampler,","AuditColorSample(")
    h="""float4 AuditColorSample(float2 uv) {float4 v=baseTex.Sample(baseSampler,uv);
      return float4(lerp(v.rgb/12.92,pow((v.rgb+0.055)/1.055,2.4),step(0.04045,v.rgb)),v.a);}
"""
    return one(text,"float4 BiochaoProbe(",h+"float4 BiochaoProbe(")

def main(d):
    from run_audit_0003 import capture
    dest=W/"Frequency";dest.mkdir(exist_ok=True)
    if not (dest/"Host").exists():shutil.copytree(W/"Host",dest/"Host")
    transform=base.dll_source
    s=read(W/"TextureFixtureVerified.json")
    if not s["pass_all"]:raise ValueError("texture transfer fixture not verified")
    # Only the explicitly attested binding profile gets the transfer variant in this diagnostic.
    p=read(W/"BindingProfiles.json")[f"{d:03}"]
    explicit=all(x["audit_override"]=="SRGB_ENCODED_AFTER" for x in p)
    def run(s):
        s=per_sample(transform(s))
        if explicit:s=one(s,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
                         'desc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;')
        return s
    base.dll_source=run
    loc=dest/f"Build{d:03}"
    (loc/"Pin.json").write_text(json.dumps(base.build_dll(d,loc,shader_transform=shader_profile if explicit else None)))
    capture(d,"coverage",bundle=dest)
if __name__=="__main__":main(int(sys.argv[1]))
