"""Caterpie focal control: read real center depth with both draws and each rival alone."""
from pathlib import Path
import copy,csv,os,shutil,subprocess,sys,json
import numpy as np
W=Path(__file__).parent
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path.insert(0,str(B))
import instrument_0003 as base
from instrument_0003 import one,tool,sha,read,ED,NAMES
from run_audit_0003 import local_asset
from verify_fixture_0004 import DT

def main():
    loc=W/"CenterGPU";loc.mkdir()
    build=loc/"Build";build.mkdir()
    header=(W/"msaa_readback_0004.hpp").read_text()
    for a,b in (
        ("Texture2DMS<float4,4> inp","Texture2D<float4> inp"),
        ("Texture2DMS<float,4> dep","Texture2D<float> dep"),
        ("uint w,h,n;inp.GetDimensions(w,h,n);","uint w,h;inp.GetDimensions(w,h);"),
        ("pos.z>=4","pos.z>=1"),
        ("inp.Load(pos.xy,pos.z)","inp.Load(int3(pos.xy,0))"),
        ("dep.Load(pos.xy,pos.z)","dep.Load(int3(pos.xy,0))"),
        ("r.position=inp.GetSamplePosition(pos.z);","r.position=float2(0,0);"),
        ("(pos.y*w+pos.x)*4+pos.z","pos.y*w+pos.x"),
        ("t.SampleDesc.Count!=4||z.SampleDesc.Count!=4","t.SampleDesc.Count!=1||z.SampleDesc.Count!=1"),
        ("D3D11_SRV_DIMENSION_TEXTURE2DMS;","D3D11_SRV_DIMENSION_TEXTURE2D;view.Texture2D.MipLevels=1;"),
        ("static_cast<size_t>(t.Width)*t.Height*4","static_cast<size_t>(t.Width)*t.Height"),
        ("(t.Height+7)/8,4","(t.Height+7)/8,1")):
        header=one(header,a,b)
    # A typeless copy is bound for read, never the active DSV or swap surface.
    (loc/"single_readback.hpp").write_text(header,encoding="utf-8")
    src=B/"HostOne/host_audit.cpp"; pin=read(B/"HostOne/Pin.json")
    if sha(src)!=pin["host_source"]:raise ValueError("unverified 1x host")
    s=src.read_text()
    s=one(s,'#include <dxgi.h>','#include <dxgi.h>\n#include "single_readback.hpp"')
    s=one(s,'        std::ifstream plan(dir/L"shared.plan");',
          '        qa4::Reader samples(s.d.Get(),s.c.Get());\n        std::ifstream plan(dir/L"shared.plan");')
    s=one(s,'            s.resolve();const auto pixels=s.capture(dir/(label+".ppm"));',
       '''            D3D11_TEXTURE2D_DESC cd{}, zd{}; s.color->GetDesc(&cd);s.gasDepth->GetDesc(&zd);
            cd.BindFlags=D3D11_BIND_SHADER_RESOURCE;zd.BindFlags=D3D11_BIND_SHADER_RESOURCE;
            ComPtr<ID3D11Texture2D> copyColor,copyDepth;
            qa4::check(s.d->CreateTexture2D(&cd,nullptr,&copyColor),"color sample alias");
            qa4::check(s.d->CreateTexture2D(&zd,nullptr,&copyDepth),"depth sample alias");
            s.c->OMSetRenderTargets(0,nullptr,nullptr);
            s.c->CopyResource(copyColor.Get(),s.color.Get());s.c->CopyResource(copyDepth.Get(),s.gasDepth.Get());
            const auto vSamples=samples.fetch(copyColor.Get(),copyDepth.Get());
            const auto hit=vSamples[483*Surface::W+449];
            std::ofstream record(dir/(label+".hit"),std::ios::binary);
            record.write(reinterpret_cast<const char*>(&hit),sizeof(hit));
            s.resolve();const auto pixels=s.capture(dir/(label+".ppm"));''')
    h=loc/"center.cpp";h.write_text(s)
    exe=loc/"center.exe"
    tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),h,"-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],build)
    original=base.dll_source
    def variant(text):
        s=original(text)
        mark="            c->UpdateSubresource(constants.Get(),0,nullptr,&gpu,0,0);"
        return one(s,mark,'''            if(const auto* chosen=std::getenv("PORT_HD_QA_CENTER_PROGRAM"))
                if(unsigned(std::atoi(chosen))!=gpu.auxPad1)return;
'''+mark)
    base.dll_source=variant
    dll_dir=loc/"DLL";dll_pin=base.build_dll(10,dll_dir)
    receipt=read(base.OLD/NAMES[10]/"FitDrawEvidence.json")
    glb,blend,_=local_asset(10,receipt)
    sys.path.insert(0,str(base.CONT/"BiochaoReusePilot"))
    from compare_family import v
    results=[]
    for pass_,program in (("normal",None),("rival-03",3),("rival-06",6)):
        root=loc/pass_
        env=v.stage(root,[dict(dex=10,path=str(glb),sha256=sha(glb),clip={})])
        fit=receipt["fit"]
        env.pop("PORT_HD_IRIS_AUDIT",None)
        env.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",
            PORT_HD_QA_FRAME_FIT=" ".join(map(str,[10,fit["model_scale"],*fit["model_translation"]])),
            PORT_HD_BIOCHAO_MAPS=str(dll_dir/"raw"),PORT_HD_BIOCHAO_VISIBILITY="offline")
        if program is not None:env["PORT_HD_QA_CENTER_PROGRAM"]=str(program)
        (root/"shared.plan").write_text("focal 10 0 0 0 0 0 180 0 0 0 0\n",encoding="ascii")
        with (root/"center.log").open("xb") as f:
            subprocess.run([str(exe),str(root),str(dll_dir/"audit.dll"),"hidden"],env=env,cwd=root,
                stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW)
        h=root/"focal.hit"; hit=np.fromfile(h,dtype=DT)[0]
        results.append(dict(pass_type=pass_,program=program,depth=float(hit["depth"]),rgba=hit["rgba"].tolist(),sha256=sha(h),host=sha(exe),dll=dll_pin["dll"]))
    assert sha(glb)==receipt["geometry_sha256"] and sha(blend)==receipt["source_sha256"]
    (W/"CaterpieCenterGPU.json").write_text(json.dumps(results,indent=2)+"\n")
    print(results,flush=True)
if __name__=="__main__":main()
