"""Surviving per-sample telemetry via matched MSAA render targets."""
from focal_probe import *
def build_header():
    s=(AUD/"msaa_readback_0004.hpp").read_text()
    s=s.replace("namespace qa4","namespace qaf")
    s=one(s,"struct Record {uint32_t rgba; float depth; float x; float y;};","struct Record {float x,y,z,w;};")
    s=one(s,"struct Row {uint rgba; float depth; float2 position;};","struct Row {float4 value;};")
    a=s.index("    uint4 b=(uint4)")
    b=s.index("    output[",a)
    s=s[:a]+"    Row r; r.value=inp.Load(pos.xy,pos.z);\n"+s[b:]
    s=s.replace("DXGI_FORMAT_R8G8B8A8_UNORM","DXGI_FORMAT_R32G32B32A32_FLOAT")
    (W/"float_reader.hpp").write_text(s,encoding="utf-8")
def build_host():
    build_header()
    root=W/"MrtHost";root.mkdir()
    src=AUD/"Host/host_samples.cpp"
    if sha(src)!=read(AUD/"Host/Pin.json")["host_source"]:raise ValueError("unverified host")
    s=src.read_text()
    s=one(s,'#include "msaa_readback_0004.hpp"','#include "msaa_readback_0004.hpp"\n#include "float_reader.hpp"')
    mark='        qa4::Reader samples(s.d.Get(),s.c.Get());'
    s=one(s,mark,mark+r'''
        qaf::Reader forensic(s.d.Get(),s.c.Get());
        D3D11_TEXTURE2D_DESC traceDesc{};s.color->GetDesc(&traceDesc);
        traceDesc.Format=DXGI_FORMAT_R32G32B32A32_FLOAT;
        traceDesc.BindFlags=D3D11_BIND_RENDER_TARGET|D3D11_BIND_SHADER_RESOURCE;
        UINT traceQual=0;
        qa4::check(s.d->CheckMultisampleQualityLevels(traceDesc.Format,4,&traceQual),"MRT format query");
        if(!traceQual)throw std::runtime_error("MRT format has no 4x support");
        ComPtr<ID3D11Texture2D> trace[2];ComPtr<ID3D11RenderTargetView> traceView[2];
        for(unsigned j=0;j<2;++j){
            qa4::check(s.d->CreateTexture2D(&traceDesc,nullptr,&trace[j]),"create focal MRT");
            qa4::check(s.d->CreateRenderTargetView(trace[j].Get(),nullptr,&traceView[j]),"focal MRT view");
        }
''')
    s=one(s,'            s.begin(true); // the ONLY color/depth/stencil clear for this capture',r'''
            s.begin(true);
            const float unset[4]={-10000,-10000,-10000,-10000};
            for(unsigned j=0;j<2;++j)s.c->ClearRenderTargetView(traceView[j].Get(),unset);
            ID3D11RenderTargetView* outputs[]={s.rt.Get(),traceView[0].Get(),traceView[1].Get()};
            s.c->OMSetRenderTargets(3,outputs,s.gasDs.Get());''')
    s=one(s,'            const auto vSamples=samples.fetch(copyColor.Get(),copyDepth.Get());',r'''
            const auto vSamples=samples.fetch(copyColor.Get(),copyDepth.Get());
            for(unsigned j=0;j<2;++j){
                const auto data=forensic.fetch(trace[j].Get(),copyDepth.Get());
                const unsigned x=a==10?430u:322u,y=a==10?396u:288u;
                std::ofstream foc(dir/(label+".mrt"+std::to_string(j)),std::ios::binary);
                foc.write(reinterpret_cast<const char*>(data.data()+(y*900+x)*4),4*sizeof(qaf::Record));
                if(!foc)throw std::runtime_error("focal payload write");
            }''')
    cpp=root/"host_mrt.cpp";cpp.write_text(s)
    exe=root/"audit.exe"
    tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),"-I"+str(AUD),"-I"+str(W),cpp,
          "-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],root)
    (root/"Pin.json").write_text(json.dumps(dict(host_source_before=sha(src),host_source=sha(cpp),host=sha(exe))))
def run(d):
    root=W/f"MRT-{d:03}";root.mkdir()
    shutil.copytree(W/"MrtHost",root/"Host")
    load=base.dll_source
    def patch(t):
        s=per_sample(load(t))
        if d==10:s=one(s,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
                         'desc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;')
        signature="float4 PS_QA_Sample(SampleInput i,bool front:SV_IsFrontFace,uint sid:SV_SampleIndex):SV_Target"
        s=one(s,signature,"""struct QAMrtOut {float4 c:SV_Target0;float4 uv:SV_Target1;float4 sampleAndGrad:SV_Target2;};
QAMrtOut PS_QA_Sample(SampleInput i,uint tri:SV_PrimitiveID,bool front:SV_IsFrontFace,uint sid:SV_SampleIndex)""")
        return one(s," return PS(o,front);\n}\nfloat4 PS_Centroid",r'''
 QAMrtOut r;r.c=PS(o,front);
 float2 q=AuditMrtUV(o);
 r.uv=float4(q,float(tri),float(auxPad1));
 float4 decoded=baseTex.SampleLevel(baseSampler,q,0);
 r.sampleAndGrad=float4(decoded.r,length(ddx_fine(q)),length(ddy_fine(q)),float(sid));
 return r;
}
float4 PS_Centroid''')
    def ps(s):
        token="baseTex.Sample(baseSampler,"
        lines=[]
        for mat in re.finditer(r"case (\d+)u: m=BioEval_",s):
            a=s.find(token,mat.end(),s.index("break;",mat.end()))+len(token)
            if a<len(token):raise ValueError("unsupported effective sampler")
            lines.append(f"case {mat[1]}u: return {s[a:split_sample(s,a)]};")
        h="float2 AuditMrtUV(Out o){switch(auxPad1){"+''.join(lines)+"default:return -1;}}\n"
        s=shader_profile(s) if d==10 else s
        return one(s,"float4 BiochaoProbe(",h+"float4 BiochaoProbe(")
    base.dll_source=patch
    p=root/f"Build{d:03}"
    (p/"Pin.json").write_text(json.dumps(base.build_dll(d,p,shader_transform=ps)))
    capture(d,"coverage",bundle=root)
if __name__=="__main__":
    if len(sys.argv)==1:build_host()
    else:run(int(sys.argv[1]))
