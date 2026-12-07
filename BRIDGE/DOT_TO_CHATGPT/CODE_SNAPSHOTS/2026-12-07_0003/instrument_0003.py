"""Build audit-only overlays from pinned 0002 sources, never in the game tree."""
import hashlib, json, os, shutil, subprocess
from pathlib import Path

LAB=Path("F:/StadionLab")
HD=LAB/"StadiumHD_Renderer_004/hd004"
ED=LAB/"StadiumHD_005A_EditorLive_004"
DATA=LAB/"StadiumHD_Biochao_Audit"
TOOLS=LAB/"msys64/clang64/bin"
HOST=DATA/"Phase03C/MatchedReference/FittedHost"
CONT=HD/"Continuidad"
WORK=Path(__file__).resolve().parent
OLD=Path(os.environ["TEMP"])/"Stadium03C-0002/C"
NAMES={10:"010_FittedGPU",11:"011_FittedGPU",98:"KrabbyGPU_FitFlags"}

def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def read(p): return json.loads(p.read_bytes())
def one(s,a,b):
    if s.count(a)!=1: raise ValueError(f"unmatched source anchor {a}")
    return s.replace(a,b)
def tool(args,out):
    with (out/"build.log").open("xb") as f:
        subprocess.run([str(TOOLS/"clang++.exe"),*map(str,args)],
           cwd=out, env=dict(os.environ,PATH=str(TOOLS)+os.pathsep+os.environ["PATH"]),
           stdout=f,stderr=subprocess.STDOUT,check=True,
           creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)

def host_source(s):
    s=one(s,".120f,1.f",".120f,0.f")
    s=one(s,'        unsigned count=0;std::ofstream f(out',
          '        auto desc=out;desc.replace_extension(".rgba");std::ofstream rgba(desc,std::ios::binary);'
          '\n        unsigned count=0;std::ofstream f(out')
    s=one(s,'            std::array<char,W*3> rgb{};',
          '            rgba.write(reinterpret_cast<const char*>(row),W*4);\n            std::array<char,W*3> rgb{};')
    s=one(s,'if(!f)throw std::runtime_error("capture write");','if(!f||!rgba)throw std::runtime_error("capture write");')
    s=one(s,"        Surface s(true,mode==L\"warp\",true,false);",r'''        Surface s(true,mode==L"warp",true,false);
        D3D11_TEXTURE2D_DESC desc{};s.color->GetDesc(&desc);
        UINT support=0,quality=0;
        check(s.d->CheckFormatSupport(desc.Format,&support),"coverage format support");
        check(s.d->CheckMultisampleQualityLevels(desc.Format,desc.SampleDesc.Count,&quality),"coverage MSAA");
        constexpr UINT required=D3D11_FORMAT_SUPPORT_TEXTURE2D|D3D11_FORMAT_SUPPORT_RENDER_TARGET|
          D3D11_FORMAT_SUPPORT_MULTISAMPLE_RENDERTARGET|D3D11_FORMAT_SUPPORT_MULTISAMPLE_RESOLVE;
        if((support&required)!=required||!quality||desc.Format!=DXGI_FORMAT_R8G8B8A8_UNORM)
          throw std::runtime_error("unsupported RGBA coverage target");
        std::cerr<<"[qa-target] format="<<unsigned(desc.Format)<<" support="<<support<<" quality="<<quality
          <<" samples="<<desc.SampleDesc.Count<<" width="<<desc.Width<<" height="<<desc.Height<<"\n";''')
    s=one(s,"            const auto m=mm(mm(q.model,q.view),q.projection);",r'''            const auto m=mm(mm(q.model,q.view),q.projection);
            std::cerr.precision(9);
            std::cerr<<"[qa-frame] label="<<label<<" tick="<<s.epoch<<" dex="<<scene.dex
              <<" requested="<<yaw<<" applied="<<scene.yaw<<" role="<<scene.role<<" fraction="<<f
              <<" stamp="<<Clock::now().time_since_epoch().count();
            for(auto* a:{&q.model,&q.view,&q.projection})for(auto v:*a)std::cerr<<" "<<v;
            std::cerr<<"\n";''')
    return s

def dll_source(s):
    # Compile a separate constant-output entry, leaving normal entry unchanged.
    s=one(s,"float4 PS(Out o,bool front:SV_IsFrontFace):SV_Target {",
          "float4 PS_AuditGeometry(Out o):SV_Target { return float4(1,1,1,1); }\n"
          "float4 PS_AuditId(Out o):SV_Target { return float4(auxPad1/255.0,auxPad1*auxPad1/255.0,0,1); }\n"
          "float4 PS(Out o,bool front:SV_IsFrontFace):SV_Target {")
    s=one(s,'Shader("PS","ps_4_0")','Shader(std::getenv("PORT_HD_QA_GEOMETRY")?"PS_AuditGeometry":(std::getenv("PORT_HD_QA_MATERIAL_ID")?"PS_AuditId":"PS"),"ps_4_0")')
    anchor="            c->UpdateSubresource(constants.Get(),0,nullptr,&gpu,0,0);"
    # Per actual submission: matrix bytes read from the exact CPU struct sent to slot b0.
    s=one(s,anchor,r'''            {
                D3D11_VIEWPORT vp{};UINT vn=1;c->RSGetViewports(&vn,&vp);
                D3D11_RECT sc{};UINT sn=1;c->RSGetScissorRects(&sn,&sc);
                if(vn!=1||sn!=1)throw std::runtime_error("audit viewport/scissor");
                std::fprintf(stderr,"[qa-bound] tick=%llu node=%zu mesh=%zu primitive=%zu viewport=%.9g,%.9g,%.9g,%.9g,%.9g,%.9g scissor=%ld,%ld,%ld,%ld",
                   (unsigned long long)tick,p.sourceOccurrence.node,p.sourceOccurrence.mesh,p.sourceOccurrence.prim,
                   vp.TopLeftX,vp.TopLeftY,vp.Width,vp.Height,vp.MinDepth,vp.MaxDepth,(long)sc.left,(long)sc.top,(long)sc.right,(long)sc.bottom);
                for(float x:gpu.mp)std::fprintf(stderr," %.9g",x);
                std::fprintf(stderr,"\n");
            }
'''+anchor)
    anchor='            c->PSSetShaderResources(0,8,tex);c->PSSetSamplers(0,8,sam);'
    s=one(s,anchor,r'''            {
                ComPtr<ID3D11BlendState> b;FLOAT factor[4]{};UINT mask=0;c->OMGetBlendState(b.GetAddressOf(),factor,&mask);
                ComPtr<ID3D11DepthStencilState> d;UINT stencil=0;c->OMGetDepthStencilState(d.GetAddressOf(),&stencil);
                ComPtr<ID3D11RasterizerState> r;c->RSGetState(r.GetAddressOf());
                D3D11_BLEND_DESC bs{};D3D11_DEPTH_STENCIL_DESC ds{};D3D11_RASTERIZER_DESC rs{};
                if(!b||!d||!r)throw std::runtime_error("audit state absent");
                b->GetDesc(&bs);d->GetDesc(&ds);r->GetDesc(&rs);
                std::fprintf(stderr,"[qa-state] tick=%llu node=%zu mesh=%zu primitive=%zu mode=%u cutoff=%.9g depth=%u,%u,%u stencil=%u cull=%u ccw=%u clip=%u scissor_on=%u msaa=%u blend=%u a2c=%u alpha_blend=%u,%u,%u sample_mask=%u encode=%u",
                    (unsigned long long)tick,p.sourceOccurrence.node,p.sourceOccurrence.mesh,p.sourceOccurrence.prim,
                    gpu.mode,gpu.uvA[3],ds.DepthEnable,ds.DepthWriteMask,ds.DepthFunc,ds.StencilEnable,
                    rs.CullMode,rs.FrontCounterClockwise,rs.DepthClipEnable,rs.ScissorEnable,rs.MultisampleEnable,
                    bs.RenderTarget[0].BlendEnable,bs.AlphaToCoverageEnable,bs.RenderTarget[0].SrcBlendAlpha,
                    bs.RenderTarget[0].DestBlendAlpha,bs.RenderTarget[0].BlendOpAlpha,mask,gpu.encode);
                for(unsigned j=0;j<8;++j){
                    D3D11_SHADER_RESOURCE_VIEW_DESC tv{};D3D11_SAMPLER_DESC ss{};
                    if(tex[j])tex[j]->GetDesc(&tv);if(sam[j])sam[j]->GetDesc(&ss);
                    std::fprintf(stderr," %u,%u,%u,%u",unsigned(tv.Format),unsigned(ss.Filter),unsigned(ss.AddressU),unsigned(ss.AddressV));
                }
                std::fprintf(stderr,"\n");
            }
'''+anchor)
    return s

def build_host(path):
    path.mkdir()
    src=HOST/"host_fitted.cpp"
    pin=read(HOST/"Build.json")
    if sha(src)!=pin["source_sha"] or sha(HOST/"StadiumHDSceneCatalogFitted.exe")!=pin["exe_sha"]: raise ValueError("host pin")
    dst=path/"host_audit.cpp";dst.write_text(host_source(src.read_text()),encoding="utf-8")
    exe=path/"audit.exe"
    tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),dst,
          "-ld3d11","-ldxgi","-ldxguid","-o",exe],path)
    return dict(host_source_before=sha(src),host_source=sha(dst),host=sha(exe))

def build_dll(dex,path,shader_transform=None):
    path.mkdir()
    base=OLD/NAMES[dex]; pinned=read(base/"RouteB_Build.json")
    src=base/"native_biochao_b.cpp"
    if sha(src)!=pinned["render_source_sha"] or sha(base/"lib_biochao_b.dll")!=pinned["dll_sha"]: raise ValueError("DLL pin")
    for n in ("bio_shader.hpp","bio_maps.hpp"):shutil.copyfile(base/n,path/n)
    if shader_transform:
        generated=path/"bio_shader.hpp"
        generated.write_text(shader_transform(generated.read_text()),encoding="utf-8")
    shutil.copytree(base/"raw",path/"raw")
    dst=path/"native_audit.cpp";dst.write_text(dll_source(src.read_text()),encoding="utf-8")
    dll=path/"audit.dll";R=HD/"Renderer";S=HD/"Audit004_CommonLighting/USUM/SmokeDx11"
    cache=LAB/"StadiumHD_004_build/fastgltf"
    gaspy=next(CONT.glob("**/GasSorted010/build_sorted.py")).parent
    includes=(CONT/"BiochaoSidecarDX11",path,ED/"GasSorted010",gaspy,ED/"GasShared009",
       gaspy.parent/"GasShared009",ED/"GasVisual008",ED/"FaceAnimation_006",ED/"EyeAblation",
       ED/"FaceDiagnosis_005",ED/"FacePreview",ED/"GasParticleProof_005",ED/"renderer/AnimatedPreview",
       LAB/"StadiumHD_005A_EditorLive_002/GasOpacity",ED/"renderer",
       LAB/"StadiumHD_005A_EditorLive_003/renderer",LAB/"StadiumHD_005A_GasHostJoin_001",
       R,R/"fastgltf/include",S,S/"NativeDraw",S/"NativeDraw/ShaderBridge")
    # Keep compiler at below-normal priority and run builds sequentially.
    tool(["-std=gnu++20","-O1","-DNDEBUG","-shared","-DFASTGLTF_USE_64BIT_FLOAT=0",
      "-DHD004_EXPLICIT_ROLE_CONTRACT=1","-DHD005_MATERIAL_MOTION_PROBE=1","-DHD005_GAS_DEPTH_OBSERVE=1",
      *["-I"+str(x) for x in includes],dst,
      *[cache/n for n in ("libfastgltf.a","libfastgltf_simdjson.a","libfastgltf_simdutf.a")],
      "-ld3d11","-ld3dcompiler","-lwindowscodecs","-lole32","-luuid","-lbcrypt","-ldxguid","-o",dll],path)
    return dict(dll_source_before=sha(src),dll_source=sha(dst),dll=sha(dll),programs=pinned["materials"],
       shader=sha(path/"bio_shader.hpp"),map_header=sha(path/"bio_maps.hpp"))
