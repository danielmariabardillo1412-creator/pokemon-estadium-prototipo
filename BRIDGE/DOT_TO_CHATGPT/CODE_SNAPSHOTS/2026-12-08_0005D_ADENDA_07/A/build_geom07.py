"""Build a GS/SO copy of the exact 06 bank; no original shader or index modification."""
import sys,os,shutil,json
from pathlib import Path
C=Path(__file__).parent
P=C.parent.parent
H=P/"Stadium03C-0005D-Adenda06"
sys.path.insert(0,str(H))
import build06 as b
from build06 import one, tool, sha, read, ED, LAB, HD, CONT
gs="""
struct QA07Vertex {float4 p:SV_Position;float2 uv0:TEXCOORD0;float2 uv1:TEXCOORD1;float3 xyz:TEXCOORD2;float3 n:TEXCOORD3;float4 t:TEXCOORD4;float4 color:COLOR0;uint id:SV_PrimitiveID;uint capture:QA07ID;};
[maxvertexcount(3)] void QA07Pass(triangle Out v[3],uint id:SV_PrimitiveID,inout TriangleStream<QA07Vertex> s) {
 [unroll]for(uint j=0;j<3;j++){QA07Vertex q;q.p=v[j].p;q.uv0=v[j].uv0;q.uv1=v[j].uv1;q.xyz=v[j].xyz;q.n=v[j].n;q.t=v[j].t;q.color=v[j].color;q.id=id;q.capture=id;s.Append(q);}
 s.RestartStrip();
}
"""
def build(k):
 z=H/("Build"+k); pin=read(z/"Pin.json")
 src=z/"native_audit.cpp";assert sha(src)==pin["source"] and sha(z/"bio_shader.hpp")==pin["shader"] and sha(z/"audit.dll")==pin["dll"]
 d=C/("Build"+k);d.mkdir()
 for name in ("bio_shader.hpp","bio_maps.hpp"):shutil.copyfile(z/name,d/name)
 s=src.read_text(); s=one(s,"#include <d3dcompiler.h>","#include <d3dcompiler.h>")
 # Insert helper after header imports, and shader at the established HLSL Out declaration.
 pos=s.index("namespace {");s=s[:pos]+'#include "geom07.hpp"\n'+s[pos:]
 i=s.index("Out VS(In v)");s=s[:i]+gs+s[i:]
 s=one(s,"}else c->DrawIndexed(p.count,0,0);",''' }else if(std::getenv("PORT_QA07_SO_DIR") && ('''+("gpu.auxPad1==1||gpu.auxPad1==4" if k=="010" else "gpu.auxPad1==1")+''')){
                    auto gs=Shader("QA07Pass","gs_5_0");qa07::draw(c,gs.Get(),p.count,gpu.auxPad1);
                }else c->DrawIndexed(p.count,0,0);''')
 cpp=d/"native_audit.cpp";cpp.write_text(s)
 so=d/"audit.dll";R=HD/"Renderer";S=HD/"Audit004_CommonLighting/USUM/SmokeDx11";cache=LAB/"StadiumHD_004_build/fastgltf";gaspy=next(CONT.glob("**/GasSorted010/build_sorted.py")).parent
 inc=(CONT/"BiochaoSidecarDX11",d,C,ED/"GasSorted010",gaspy,ED/"GasShared009",gaspy.parent/"GasShared009",ED/"GasVisual008",ED/"FaceAnimation_006",ED/"EyeAblation",ED/"FaceDiagnosis_005",ED/"FacePreview",ED/"GasParticleProof_005",ED/"renderer/AnimatedPreview",LAB/"StadiumHD_005A_EditorLive_002/GasOpacity",ED/"renderer",LAB/"StadiumHD_005A_EditorLive_003/renderer",LAB/"StadiumHD_005A_GasHostJoin_001",R,R/"fastgltf/include",S,S/"NativeDraw",S/"NativeDraw/ShaderBridge")
 tool(["-std=gnu++20","-O1","-DNDEBUG","-shared","-DFASTGLTF_USE_64BIT_FLOAT=0","-DHD004_EXPLICIT_ROLE_CONTRACT=1","-DHD005_MATERIAL_MOTION_PROBE=1","-DHD005_GAS_DEPTH_OBSERVE=1",*["-I"+str(x) for x in inc],cpp,*[cache/n for n in ("libfastgltf.a","libfastgltf_simdjson.a","libfastgltf_simdutf.a")],"-ld3d11","-ld3dcompiler","-lwindowscodecs","-lole32","-luuid","-lbcrypt","-ldxguid","-o",so],d)
 (d/"Pin.json").write_text(json.dumps(dict(old=pin,source=sha(cpp),dll=sha(so),header=sha(C/"geom07.hpp"))))
if __name__=="__main__":build(sys.argv[1])
