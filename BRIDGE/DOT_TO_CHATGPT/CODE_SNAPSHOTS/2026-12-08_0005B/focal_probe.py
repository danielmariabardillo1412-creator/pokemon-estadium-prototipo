"""Capture actual HLSL inputs, sampled texels and output in one focal invocation."""
from pathlib import Path
import os,json,shutil,sys,re
W=Path(__file__).parent
P=W.parent/"Stadium03C-0005"
AUD=W.parent/"Stadium03C-0004"
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path[:0]=[str(P),str(AUD),str(B)]
import instrument_0003 as base
from instrument_0003 import one,read,sha,tool,ED
from sample_frequency_0004 import per_sample,shader_profile
from run_audit_0003 import capture
from trace_shader_0005 import split_sample

def host():
    p=W/"FocalHost";p.mkdir()
    src=AUD/"Host/host_samples.cpp"
    pin=read(AUD/"Host/Pin.json")
    if sha(src)!=pin["host_source"]:raise ValueError("unverified host source")
    s=src.read_text()
    h=r'''
        D3D11_BUFFER_DESC traceDesc{};
        traceDesc.ByteWidth=8*4*5*16;
        traceDesc.Usage=D3D11_USAGE_DEFAULT;traceDesc.BindFlags=D3D11_BIND_UNORDERED_ACCESS;
        traceDesc.MiscFlags=D3D11_RESOURCE_MISC_BUFFER_STRUCTURED;traceDesc.StructureByteStride=16;
        ComPtr<ID3D11Buffer> traceData,traceStage;
        qa4::check(s.d->CreateBuffer(&traceDesc,nullptr,&traceData),"focal buffer");
        D3D11_UNORDERED_ACCESS_VIEW_DESC traceView{};
        traceView.ViewDimension=D3D11_UAV_DIMENSION_BUFFER;
        traceView.Format=DXGI_FORMAT_UNKNOWN;traceView.Buffer.NumElements=8*4*5;
        ComPtr<ID3D11UnorderedAccessView> traceUAV;
        qa4::check(s.d->CreateUnorderedAccessView(traceData.Get(),&traceView,&traceUAV),"focal UAV");
        traceDesc.Usage=D3D11_USAGE_STAGING;traceDesc.BindFlags=0;traceDesc.MiscFlags=0;
        traceDesc.CPUAccessFlags=D3D11_CPU_ACCESS_READ;traceDesc.StructureByteStride=0;
        qa4::check(s.d->CreateBuffer(&traceDesc,nullptr,&traceStage),"focal staging");
'''
    s=one(s,'        qa4::Reader samples(s.d.Get(),s.c.Get());', '        qa4::Reader samples(s.d.Get(),s.c.Get());' + h)
    s=one(s,'            s.begin(true); // the ONLY color/depth/stencil clear for this capture',r'''
            s.begin(true);
            const UINT sentinel[]={0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu};
            s.c->ClearUnorderedAccessViewUint(traceUAV.Get(),sentinel);
            s.c->OMSetRenderTargetsAndUnorderedAccessViews(1,s.rt.GetAddressOf(),s.gasDs.Get(),1,1,traceUAV.GetAddressOf(),nullptr);''')
    s=one(s,'            s.resolve();s.capture(dir/(label+".before.ppm"));',r'''
            ID3D11UnorderedAccessView* nullTrace=nullptr;
            s.c->OMSetRenderTargetsAndUnorderedAccessViews(0,nullptr,nullptr,1,1,&nullTrace,nullptr);
            s.c->CopyResource(traceStage.Get(),traceData.Get());
            D3D11_MAPPED_SUBRESOURCE traced{};
            qa4::check(s.c->Map(traceStage.Get(),0,D3D11_MAP_READ,0,&traced),"focal read");
            std::ofstream traceFile(dir/(label+".focal"),std::ios::binary);
            traceFile.write(static_cast<const char*>(traced.pData),traceDesc.ByteWidth);
            s.c->Unmap(traceStage.Get(),0);
            if(!traceFile)throw std::runtime_error("focal write");
            s.resolve();s.capture(dir/(label+".before.ppm"));''')
    h=p/"host_focal.cpp";h.write_text(s)
    exe=p/"audit.exe"
    tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),"-I"+str(AUD),h,
          "-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],p)
    (p/"Pin.json").write_text(json.dumps(dict(host_source_before=sha(src),host_source=sha(h),host=sha(exe))))

def build_and_run(d):
    focal={10:(430,396,4),11:(322,288,3)}[d]
    loc=W/f"Focal-{d:03}";loc.mkdir()
    shutil.copytree(W/"FocalHost",loc/"Host")
    load=base.dll_source
    def patch(t):
        s=per_sample(load(t))
        if d==10:s=one(s,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
                         'desc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;')
        signature="float4 PS_QA_Sample(SampleInput i,bool front:SV_IsFrontFace,uint sid:SV_SampleIndex)"
        s=one(s,signature,"[earlydepthstencil]\n"+signature.replace("bool front:SV_IsFrontFace","uint prim:SV_PrimitiveID,bool front:SV_IsFrontFace"))
        s=one(s," return PS(o,front);\n}\nfloat4 PS_Centroid",f""" float4 c=PS(o,front);
 if(uint(i.p.x)=={focal[0]}u&&uint(i.p.y)=={focal[1]}u&&auxPad0=={focal[2]}u&&auxPad1>0u&&auxPad1<8u){{
    AuditWrite(o,i.uv0,sid,prim,c);
 }}
 return c;
}}
float4 PS_Centroid""")
        mark="            c->UpdateSubresource(constants.Get(),0,nullptr,&gpu,0,0);"
        return one(s,mark,"            gpu.auxPad0=uint32_t(tick);\n"+mark)
    def ps(s):
        token="baseTex.Sample(baseSampler,"
        lines=[]
        for mat in re.finditer(r"case (\d+)u: m=BioEval_",s):
            start=s.find(token,mat.end(),s.index("break;",mat.end()))+len(token)
            if start<len(token):raise ValueError("unsupported effective sampler")
            stop=split_sample(s,start)
            lines.append(f"case {mat[1]}u: q={s[start:stop]};break;")
        s=shader_profile(s) if d==10 else s
        h="""RWStructuredBuffer<float4> FocalUAV:register(u1);
        void AuditWrite(Out o,float2 directUV,uint sampleIndex,uint tri,float4 value){
          float2 q=0;
          switch(auxPad1){"""+''.join(lines)+"""}
          uint k=(auxPad1*4u+sampleIndex)*5u;
          FocalUAV[k]=float4(q,o.p.z,float(tri));
          FocalUAV[k+1]=float4(value);
          FocalUAV[k+2]=float4(o.uv0,directUV);
          float2 scale=0;uint tx,ty,levels;baseTex.GetDimensions(0,tx,ty,levels);
          FocalUAV[k+3]=float4(tx,ty,levels,baseTex.CalculateLevelOfDetail(baseSampler,q));
          FocalUAV[k+4]=baseTex.SampleLevel(baseSampler,q,0);
        }
        """
        return one(s,"float4 BiochaoProbe(",h+"float4 BiochaoProbe(")
    base.dll_source=patch
    p=loc/f"Build{d:03}"
    (p/"Pin.json").write_text(json.dumps(base.build_dll(d,p,shader_transform=ps)))
    capture(d,"coverage",bundle=loc)
if __name__=="__main__":
    if len(sys.argv)==1:host()
    else:build_and_run(int(sys.argv[1]))
