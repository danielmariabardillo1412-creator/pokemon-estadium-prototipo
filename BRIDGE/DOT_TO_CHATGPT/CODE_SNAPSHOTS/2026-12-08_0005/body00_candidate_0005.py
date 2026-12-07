"""Krabby Body00 experiment only, bound to its checked source trace."""
from level_candidate_0005 import *
from trace_shader_0005 import split_sample

def main():
 d=98;k="098";tr=read(W/"098-TextureTrace.json")
 good=[]
 for row in tr:
    for pt in row["points"]:
        if max(pt.get("input_uv_abs_diff",[1]))>=.0001:continue
        cpu=pt["blender_uv_prediction"];ref=pt["blender"]
        a=max(abs(x-y) for x,y in zip(cpu["interpolate_before_decode"],ref))
        b=max(abs(x-y) for x,y in zip(cpu["decode_before_interpolate"],ref))
        if a<=2 and b>=8:good.append(pt)
 if len(good)<2:raise ValueError("insufficient identified points")
 loc=W/"Body00";loc.mkdir()
 (loc/"Basis.json").write_text(json.dumps(dict(preflight_points=[dict(x=p["x"],y=p["y"],sample=p["sample"]) for p in good],trace_sha256=base.sha(W/"098-TextureTrace.json")),indent=2))
 load=base.dll_source
 def patch(t):
    s=per_sample(load(t))
    return one(s,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
              'desc.Format=(srgb&&!(g.args.auxPad1==1u&&slot==0u))?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;')
 def ps(text):
    text=force(text)
    start=text.index("case 1u: m=BioEval_Body00(")+len("case 1u: m=BioEval_Body00(")
    end=split_sample(text,start)
    text=text[:start]+"Body00Transfer("+text[start:end]+")"+text[end:]
    mark="float4 BiochaoProbe("
    return one(text,mark,"""float4 Body00Transfer(float4 x){
      x.rgb=lerp(x.rgb/12.92,pow((x.rgb+.055)/1.055,2.4),step(.04045,x.rgb));return x;
    }
"""+mark)
 base.dll_source=patch
 shutil.copytree(P/"Host",loc/"Host")
 out=loc/"Build098"
 (out/"Pin.json").write_text(json.dumps(base.build_dll(d,out,shader_transform=ps)))
 capture(d,"coverage",bundle=loc)
if __name__=="__main__":main()
