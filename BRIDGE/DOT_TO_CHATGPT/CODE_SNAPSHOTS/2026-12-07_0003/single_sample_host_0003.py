"""One-variable experiment: same fitted host and DSV format, one sample, no resolve."""
import json
from instrument_0003 import *

def overlay(s):
    s=one(s,'        if(!fireSample)throw std::runtime_error("004 requires 4x color/depth");','')
    s=one(s,'gasView.ViewDimension=D3D11_DSV_DIMENSION_TEXTURE2DMS;',
          'gasView.ViewDimension=fireSample?D3D11_DSV_DIMENSION_TEXTURE2DMS:D3D11_DSV_DIMENSION_TEXTURE2D;')
    s=one(s,'            const DepthOwnerStamp stamp{OwnerMagic,0x004A0001u,w,h,4,OwnerVersion,epoch};',
          '            D3D11_TEXTURE2D_DESC sampleDesc{};color->GetDesc(&sampleDesc);\n'
          '            const DepthOwnerStamp stamp{OwnerMagic,0x004A0001u,w,h,sampleDesc.SampleDesc.Count,OwnerVersion,epoch};')
    s=one(s,'Surface s(true,mode==L"warp",true,false);','Surface s(true,mode==L"warp",false,false);')
    return s
if __name__=="__main__":
    root=WORK/"HostOne";root.mkdir()
    src=HOST/"host_fitted.cpp"
    pin=read(HOST/"Build.json")
    if sha(src)!=pin["source_sha"]:raise ValueError("unverified fitted host")
    code=root/"host_audit.cpp";code.write_text(overlay(host_source(src.read_text())),encoding="utf-8")
    exe=root/"audit.exe"
    tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),code,
          "-ld3d11","-ldxgi","-ldxguid","-o",exe],root)
    (root/"Pin.json").write_text(json.dumps(dict(host_source_before=sha(src),host_source=sha(code),host=sha(exe))))
