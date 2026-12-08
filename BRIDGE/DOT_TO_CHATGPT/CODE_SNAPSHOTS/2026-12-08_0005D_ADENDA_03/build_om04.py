"""Build separate audit DLL with exact HLSL and optional OM sample mask."""
import os,sys,json,shutil
from pathlib import Path
C=Path(__file__).parent
P=C.parent
sys.path.insert(0,str(Path(os.environ["TEMP"])/"Stadium03C-0003"))
from instrument_0003 import one, tool, sha, read, ED, LAB, HD, CONT
src=P/"Stadium03C-0005D-Adenda02/010/Build010"
assert sha(src/"native_audit.cpp")==read(src/"Pin.json")["dll_source"]
path=C/"OM010";path.mkdir()
for n in ("bio_shader.hpp","bio_maps.hpp"):shutil.copyfile(src/n,path/n)
s=(src/"native_audit.cpp").read_text()
s=one(s,'        Check(d->CreatePixelShader(p->GetBufferPointer(),p->GetBufferSize(),nullptr,ps.GetAddressOf()),"pixel shader");','''        if(const auto* out=std::getenv("PORT_QA_MSAA_PS_BYTECODE")){
            std::ofstream g{out,std::ios::binary};g.write(
              static_cast<const char*>(p->GetBufferPointer()),p->GetBufferSize()); if(!g)throw std::runtime_error("PS witness");
        }
        Check(d->CreatePixelShader(p->GetBufferPointer(),p->GetBufferSize(),nullptr,ps.GetAddressOf()),"pixel shader");''')
s=one(s,'            c->OMSetBlendState(p.blend.Get(),nullptr,0xFFFFFFFFu);c->OMSetDepthStencilState(p.depth.Get(),0);','''            UINT qaSampleMask=0xFFFFFFFFu;
            if(const auto* q=std::getenv("PORT_QA_MSAA_OM_SAMPLE")){
                if(q[1]!=0||q[0]<'0'||q[0]>'3')throw std::runtime_error("sample mask selector");
                qaSampleMask=1u<<unsigned(q[0]-'0');
            }
            c->OMSetBlendState(p.blend.Get(),nullptr,qaSampleMask);c->OMSetDepthStencilState(p.depth.Get(),0);''')
cpp=path/"native_audit.cpp";cpp.write_text(s)
dll=path/"audit.dll";R=HD/"Renderer";S=HD/"Audit004_CommonLighting/USUM/SmokeDx11"
cache=LAB/"StadiumHD_004_build/fastgltf"
gaspy=next(CONT.glob("**/GasSorted010/build_sorted.py")).parent
includes=(CONT/"BiochaoSidecarDX11",path,ED/"GasSorted010",gaspy,ED/"GasShared009",
       gaspy.parent/"GasShared009",ED/"GasVisual008",ED/"FaceAnimation_006",ED/"EyeAblation",
       ED/"FaceDiagnosis_005",ED/"FacePreview",ED/"GasParticleProof_005",ED/"renderer/AnimatedPreview",
       LAB/"StadiumHD_005A_EditorLive_002/GasOpacity",ED/"renderer",
       LAB/"StadiumHD_005A_EditorLive_003/renderer",LAB/"StadiumHD_005A_GasHostJoin_001",
       R,R/"fastgltf/include",S,S/"NativeDraw",S/"NativeDraw/ShaderBridge")
tool(["-std=gnu++20","-O1","-DNDEBUG","-shared","-DFASTGLTF_USE_64BIT_FLOAT=0",
      "-DHD004_EXPLICIT_ROLE_CONTRACT=1","-DHD005_MATERIAL_MOTION_PROBE=1","-DHD005_GAS_DEPTH_OBSERVE=1",
      *["-I"+str(x) for x in includes],cpp,
      *[cache/n for n in ("libfastgltf.a","libfastgltf_simdjson.a","libfastgltf_simdutf.a")],
      "-ld3d11","-ld3dcompiler","-lwindowscodecs","-lole32","-luuid","-lbcrypt","-ldxguid","-o",dll],path)
(path/"Pin.json").write_text(json.dumps(dict(dll=sha(dll),dll_source=sha(cpp),historical_dll_source=sha(src/"native_audit.cpp"),shader=sha(path/"bio_shader.hpp"),mapping=sha(path/"bio_maps.hpp")),indent=2))
