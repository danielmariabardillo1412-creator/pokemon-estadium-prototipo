"""CPU-proven Caterpie sampling experiment, never a global material override."""
import instrument_0003 as base
from instrument_0003 import *

def variant(s):
    s=s0(s)
    # The authoring profile under test stores one known byte sRGB atlas.
    # Preserve the exact texels and use LINEAR sampler on its UNORM view.
    s=one(s,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
          'desc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;')
    return s

s0=base.dll_source
if __name__=="__main__":
    # Explicit, pinned QA fixture only. Do not infer this profile by species name in production.
    old=OLD/NAMES[10]
    binds=read(old/"TextureBindings.json")
    if len(binds)!=6 or any(len(m["textures"])!=1 or m["textures"][0]["color_space"]!="sRGB" or m["textures"][0]["interpolation"]!="Linear" for m in binds):
        raise ValueError("unapproved sampling fixture")
    if len({m["textures"][0]["sha256"] for m in binds})!=1:raise ValueError("unexpected atlas")
    base.dll_source=variant
    location=WORK/"BuildFilter010"
    def patch(text):
        anchor="float4 BiochaoProbe(Out o,bool front)"
        helper="""float4 AuditColorSample(float2 uv) {
            float4 v=baseTex.Sample(baseSampler,uv);
            float3 rgb=lerp(v.rgb/12.92,pow((v.rgb+0.055)/1.055,2.4),step(0.04045,v.rgb));
            return float4(rgb,v.a);
        }
        """
        if text.count("baseTex.Sample(baseSampler,")!=len(binds):raise ValueError("unexpected sampler expression")
        text=text.replace("baseTex.Sample(baseSampler,","AuditColorSample(")
        text=one(text,anchor,helper+anchor)
        return text
    build=base.build_dll(10,location,shader_transform=patch)
    (location/"Pin.json").write_text(json.dumps(build))
