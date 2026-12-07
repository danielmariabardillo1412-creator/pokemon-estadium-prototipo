"""Read color/depth sample planes at the last pre-resolve point in the audit host."""
import os,sys,shutil,json
from pathlib import Path
W=Path(__file__).parent
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path.insert(0,str(B))
from instrument_0003 import one, tool, sha, read, ED, NAMES

def build():
    src=B/"Host/host_audit.cpp"; pin=read(B/"Host/Pin.json")
    if sha(src)!=pin["host_source"]:raise ValueError("unverified baseline host source")
    o=W/"Host";o.mkdir()
    s=src.read_text(encoding="utf-8-sig")
    s=one(s,'#include <dxgi.h>','#include <dxgi.h>\n#include "msaa_readback_0004.hpp"')
    s=one(s,'        std::ifstream plan(dir/L"shared.plan");',
          '        qa4::Reader samples(s.d.Get(),s.c.Get());\n        std::ifstream plan(dir/L"shared.plan");')
    s=one(s,'            s.resolve();const auto pixels=s.capture(dir/(label+".ppm"));',
          '''            s.resolve();s.capture(dir/(label+".before.ppm"));
            D3D11_TEXTURE2D_DESC cd{}, zd{}; s.color->GetDesc(&cd);s.gasDepth->GetDesc(&zd);
            cd.BindFlags=D3D11_BIND_SHADER_RESOURCE;zd.BindFlags=D3D11_BIND_SHADER_RESOURCE;
            ComPtr<ID3D11Texture2D> copyColor,copyDepth;
            qa4::check(s.d->CreateTexture2D(&cd,nullptr,&copyColor),"color sample alias");
            qa4::check(s.d->CreateTexture2D(&zd,nullptr,&copyDepth),"depth sample alias");
            s.c->OMSetRenderTargets(0,nullptr,nullptr);
            s.c->CopyResource(copyColor.Get(),s.color.Get());
            s.c->CopyResource(copyDepth.Get(),s.gasDepth.Get());
            const auto vSamples=samples.fetch(copyColor.Get(),copyDepth.Get());
            std::ofstream planes(dir/(label+".samples"),std::ios::binary);
            planes.write(reinterpret_cast<const char*>(vSamples.data()),vSamples.size()*sizeof(qa4::Record));
            if(!planes)throw std::runtime_error("sample plane write");
            s.resolve();const auto pixels=s.capture(dir/(label+".ppm"));''')
    cpp=o/"host_samples.cpp";cpp.write_text(s,encoding="utf-8")
    exe=o/"audit.exe"
    tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),"-I"+str(W),cpp,
          "-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],o)
    (o/"Pin.json").write_text(json.dumps(dict(host_source_before=sha(src),host_source=sha(cpp),host=sha(exe),readback=sha(W/"msaa_readback_0004.hpp"))))

def capture(d):
    from run_audit_0003 import capture as legacy
    buildpath=B/f"Build{d:03}"; dst=W/f"Build{d:03}";dst.mkdir()
    for f in ("audit.dll","Pin.json"):shutil.copyfile(buildpath/f,dst/f)
    # Copy the small resource catalog used by this diagnostic as immutable inputs.
    shutil.copytree(buildpath/"raw",dst/"raw")
    legacy(d,"coverage",bundle=W)
    earlier=B/f"{d:03}-coverage"; now=W/f"{d:03}-coverage"
    a,b=read(earlier/"Receipt.json"),read(now/"Receipt.json")
    evidence=[]
    for p,q in zip(a["views"],b["views"],strict=True):
        if p["label"]!=q["label"] or p["draws"]!=q["draws"]:raise ValueError("readback changed draw contract")
        before=now/(q["label"]+".before.rgba")
        if sha(before)!=q["rgba_sha256"]:raise ValueError("same render before/after readback changed resolve")
        f=now/(q["label"]+".samples")
        if f.stat().st_size!=900*650*4*16:raise ValueError("incomplete sample dump")
        evidence.append(dict(label=q["label"],draws=len(q["draws"]),byte_identical_with_0003=(p["rgba_sha256"]==q["rgba_sha256"]), same_draw_before_after_equal=True,
                             rgba_sha256=q["rgba_sha256"],sample_sha256=sha(f),sample_bytes=f.stat().st_size))
    (W/f"{d:03}-SampleWitness.json").write_text(json.dumps(evidence,indent=2)+"\n")

if __name__=="__main__":
    if len(sys.argv)==1:build()
    else:capture(int(sys.argv[1]))
