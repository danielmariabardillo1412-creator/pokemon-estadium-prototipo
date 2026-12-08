"""Build exact Adenda05 host with focal side channel, and instrumentation-only DLL copies."""
import shutil,sys,os,json,re
from pathlib import Path
C=Path(__file__).parent
P=C.parent
A=P/"Stadium03C-0005D-Adenda04"
B=P/"Stadium03C-0005D-Adenda05"
sys.path.insert(0,str(Path(os.environ["TEMP"])/"Stadium03C-0003"))
from instrument_0003 import one, tool, sha, read, ED, LAB, HD, CONT, TOOLS
def host():
 path=C/"Host";path.mkdir()
 b=B/"Views/source.cpp";pin=read(B/"Views/Pin.json");assert sha(b)==pin["source"] and sha(B/"Views/audit.exe")==pin["host"]
 s=b.read_text()
 s=one(s,'#include "reader_views.hpp"','#include "same_draw06.hpp"')
 s=one(s,'        qa4::Reader samples(s.d.Get(),s.c.Get());','        qa06::Bank bank(s.d.Get(),s.c.Get(),dir);')
 s=one(s,'            s.begin(true); // the ONLY color/depth/stencil clear for this capture','            s.begin(true); bank.bind(s.color.Get(),s.rt.Get(),s.gasDs.Get());')
 i=s.index('            const auto* mode=std::getenv("PORT_QA_MSAA_MODE");')
 j=s.index('            receipt<<label',i)
 s=s[:i]+'''            bank.fetch(s.color.Get(),s.gasDepth.Get(),dir/(label+".probe"));
            const unsigned pixels=0;
'''+s[j:]
 cpp=path/"source.cpp";cpp.write_text(s)
 exe=path/"audit.exe"
 tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),"-I"+str(C),"-I"+str(A),"-I"+str(P/"Stadium03C-0004"),cpp,
 "-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],path)
 (path/"Pin.json").write_text(json.dumps(dict(old=pin,source=sha(cpp),exe=sha(exe),header=sha(C/"same_draw06.hpp"))))
def dll(d):
 k=f"{d:03}"
 b=P/"Stadium03C-0005D-Adenda02"/k/f"Build{k}"
 v=next(x for x in read(B/"Views-Receipts.json") if x["species"]==k)["pins"]["scene"]
 for n,key in (("native_audit.cpp","dll_source"),("audit.dll","dll"),("bio_shader.hpp","shader"),("bio_maps.hpp","map_header")):
  assert sha(b/n)==v[key]
 path=C/f"Build{k}";path.mkdir()
 shutil.copyfile(b/"bio_maps.hpp",path/"bio_maps.hpp")
 s=(b/"bio_shader.hpp").read_text()
 defs="""static float2 QA06_EFFECTIVE;
static float4 QA06_RAW;
static float4 QA06_DECODED;
static float4 QA06_BASE;
float4 QA06Read(float2 uv){QA06_EFFECTIVE=uv; QA06_RAW=baseTex.Sample(baseSampler,uv);QA06_DECODED=QA06_RAW;return QA06_RAW;}
"""
 if d==10:
  s=one(s,"float4 AuditColorSample(float2 uv)",defs+"float4 AuditColorSample(float2 uv)")
  s=one(s,"float4 v=baseTex.Sample(baseSampler,uv);","float4 v=QA06Read(uv);")
  s=one(s,"return float4(lerp(v.rgb/12.92,pow((v.rgb+0.055)/1.055,2.4),step(0.04045,v.rgb)),v.a);","QA06_DECODED=float4(lerp(v.rgb/12.92,pow((v.rgb+0.055)/1.055,2.4),step(0.04045,v.rgb)),v.a);return QA06_DECODED;")
 else:
  assert s.count("baseTex.Sample(baseSampler,")==2
  i=s.index("float4 BiochaoProbe(")
  s=s[:i]+defs+s[i:].replace("baseTex.Sample(baseSampler,","QA06Read(")
 s=one(s,"if(mode==1 && m.alpha<uvA.w) discard;return","if(mode==1 && m.alpha<uvA.w) discard;QA06_BASE=float4(m.base,m.alpha);return")
 (path/"bio_shader.hpp").write_text(s)
 src=(b/"native_audit.cpp").read_text()
 signature="float4 PS_QA_Sample(SampleInput i,bool front:SV_IsFrontFace,uint sid:SV_SampleIndex):SV_Target {"
 a0=src.index(signature); a1=src.index("float4 PS_Centroid",a0)
 base=src[a0:a1]
 new=base.replace(signature,"QA06Output PS_QA06(SampleInput i,uint prim:SV_PrimitiveID,bool front:SV_IsFrontFace,uint cov:SV_Coverage,uint sid:SV_SampleIndex){")
 new=one(new," return PS(o,front);",''' QA06_EFFECTIVE=0; QA06_RAW=0; QA06_DECODED=0; QA06_BASE=0;
 QA06Output r;
 r.color=PS(o,front);
 r.id=float4(float(prim),float(auxPad1),float(sid),float(cov));
 r.uv=float4(QA06_EFFECTIVE,o.uv0);
 r.derv=float4(ddx(QA06_EFFECTIVE),ddy(QA06_EFFECTIVE));
 r.raw=QA06_RAW;
 r.decoded=QA06_DECODED;
 r.base=QA06_BASE;
 r.extra=float4(o.p.z,baseTex.CalculateLevelOfDetail(baseSampler,QA06_EFFECTIVE),o.uv1);
 return r;''')
 src=src[:a1]+'''struct QA06Output {
 float4 color:SV_Target0; float4 id:SV_Target1; float4 uv:SV_Target2; float4 derv:SV_Target3;
 float4 raw:SV_Target4; float4 decoded:SV_Target5; float4 base:SV_Target6; float4 extra:SV_Target7;
};
'''+new+src[a1:]
 src=one(src,'?"PS_AuditId":"PS_QA_Sample")','?"PS_AuditId":(std::getenv("PORT_QA06_TRACE")?"PS_QA06":"PS_QA_Sample"))')
 # In the observational variant no index masking at all; original bound buffer
 # reaches the same DrawIndexed in the unmasked branch.
 i=src.index("                if(gpu.auxPad1==",src.index('IASetIndexBuffer(p.ib.Get(),DXGI_FORMAT_R32_UINT,0);',src.index('[qa-state]')))
 j=src.index("){",i)
 src=src[:j]+' && !std::getenv("PORT_QA06_TRACE")'+src[j:]
 src=one(src,'            c->PSSetShaderResources(0,8,tex);', '''            if(std::getenv("PORT_QA06_TRACE")&&tex[0]&&sam[0]){
                D3D11_SHADER_RESOURCE_VIEW_DESC srv{};tex[0]->GetDesc(&srv);
                ComPtr<ID3D11Resource> res;tex[0]->GetResource(&res);
                ComPtr<ID3D11Texture2D> t;Check(res.As(&t),"qa06 bound color texture");
                D3D11_TEXTURE2D_DESC td{};t->GetDesc(&td);D3D11_SAMPLER_DESC ss{};sam[0]->GetDesc(&ss);
                std::fprintf(stderr,"[qa06-srv] program=%u width=%u height=%u resourceFormat=%u srvFormat=%u dimension=%u mip=%u count=%u resourceMips=%u filter=%u uvw=%u,%u,%u bias=%.9g anisot=%u minmax=%.9g,%.9g\\n",
                  gpu.auxPad1,td.Width,td.Height,td.Format,srv.Format,srv.ViewDimension,srv.Texture2D.MostDetailedMip,srv.Texture2D.MipLevels,td.MipLevels,
                  ss.Filter,ss.AddressU,ss.AddressV,ss.AddressW,ss.MipLODBias,ss.MaxAnisotropy,ss.MinLOD,ss.MaxLOD);
            }
            c->PSSetShaderResources(0,8,tex);''')
 cpp=path/"native_audit.cpp";cpp.write_text(src)
 so=path/"audit.dll";R=HD/"Renderer";S=HD/"Audit004_CommonLighting/USUM/SmokeDx11";cache=LAB/"StadiumHD_004_build/fastgltf";gaspy=next(CONT.glob("**/GasSorted010/build_sorted.py")).parent
 inc=(CONT/"BiochaoSidecarDX11",path,ED/"GasSorted010",gaspy,ED/"GasShared009",gaspy.parent/"GasShared009",ED/"GasVisual008",ED/"FaceAnimation_006",ED/"EyeAblation",ED/"FaceDiagnosis_005",ED/"FacePreview",ED/"GasParticleProof_005",ED/"renderer/AnimatedPreview",LAB/"StadiumHD_005A_EditorLive_002/GasOpacity",ED/"renderer",LAB/"StadiumHD_005A_EditorLive_003/renderer",LAB/"StadiumHD_005A_GasHostJoin_001",R,R/"fastgltf/include",S,S/"NativeDraw",S/"NativeDraw/ShaderBridge")
 tool(["-std=gnu++20","-O1","-DNDEBUG","-shared","-DFASTGLTF_USE_64BIT_FLOAT=0","-DHD004_EXPLICIT_ROLE_CONTRACT=1","-DHD005_MATERIAL_MOTION_PROBE=1","-DHD005_GAS_DEPTH_OBSERVE=1",*["-I"+str(x) for x in inc],cpp,*[cache/n for n in ("libfastgltf.a","libfastgltf_simdjson.a","libfastgltf_simdutf.a")],"-ld3d11","-ld3dcompiler","-lwindowscodecs","-lole32","-luuid","-lbcrypt","-ldxguid","-o",so],path)
 (path/"Pin.json").write_text(json.dumps(dict(original=v,source=sha(cpp),shader=sha(path/"bio_shader.hpp"),dll=sha(so))))
if __name__=="__main__":
 if sys.argv[1]=="host":host()
 else:dll(int(sys.argv[1]))


