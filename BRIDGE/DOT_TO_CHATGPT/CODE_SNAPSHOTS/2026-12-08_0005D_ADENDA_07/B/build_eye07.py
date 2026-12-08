"""Build only the isolated 011 eye-policy candidate from exact Adenda 06 inputs."""
import os, re, sys, json
from pathlib import Path
C=Path(__file__).resolve().parent
P=C.parent.parent
PREV=P/"Stadium03C-0005D-Adenda06"
sys.path.insert(0,str(PREV))
from build06 import one, tool, sha, read, ED, LAB, HD, CONT
PIN="cf9185a70879dc488a8826a7870bb71850ec838ed1c4f95e48a17e0b15e0ab75"
BASE=PREV/"Build011"
TGT=C/"BuildEyeB"
MAP_PIN="6bdddc9851a1a5137dcdc262da7380e2b01c4dcdd3ddd427b5fa2646a5d8da0c"

def build():
    pins=read(BASE/"Pin.json")
    assert sha(BASE/"audit.dll")==pins["dll"]==PIN
    assert sha(BASE/"native_audit.cpp")==pins["source"]
    assert sha(BASE/"bio_shader.hpp")==pins["shader"]
    assert sha(BASE/"bio_maps.hpp")==pins["original"]["map_header"]
    raw=P/"Stadium03C-0005D-Adenda02/011/Build011/raw"/(MAP_PIN+".rgba")
    assert raw.stat().st_size==256*512*4 and sha(raw)==MAP_PIN
    TGT.mkdir()
    maps=(BASE/"bio_maps.hpp").read_text()
    change='BioMap(0,"'+MAP_PIN+'",256,512,1,0,0);'
    maps=one(maps,change,change.replace("512,1,","512,0,"))
    (TGT/"bio_maps.hpp").write_text(maps)
    s=(BASE/"bio_shader.hpp").read_text()
    orig="QA06_DECODED=QA06_RAW;return QA06_RAW;"
    patch="""QA06_DECODED=QA06_RAW;
  if(auxPad1==2u){
    float3 c=QA06_RAW.rgb;
    QA06_DECODED.rgb=lerp(c/12.92,pow((c+0.055)/1.055,2.4),step(0.04045,c));
  }
  return QA06_DECODED;"""
    (TGT/"bio_shader.hpp").write_text(one(s,orig,patch))
    cpp=TGT/"native_audit.cpp"
    cpp.write_bytes((BASE/"native_audit.cpp").read_bytes())
    so=TGT/"audit.dll"
    R=HD/"Renderer"; S=HD/"Audit004_CommonLighting/USUM/SmokeDx11"
    cache=LAB/"StadiumHD_004_build/fastgltf"; gaspy=next(CONT.glob("**/GasSorted010/build_sorted.py")).parent
    inc=(CONT/"BiochaoSidecarDX11",TGT,ED/"GasSorted010",gaspy,ED/"GasShared009",gaspy.parent/"GasShared009",ED/"GasVisual008",ED/"FaceAnimation_006",ED/"EyeAblation",ED/"FaceDiagnosis_005",ED/"FacePreview",ED/"GasParticleProof_005",ED/"renderer/AnimatedPreview",LAB/"StadiumHD_005A_EditorLive_002/GasOpacity",ED/"renderer",LAB/"StadiumHD_005A_EditorLive_003/renderer",LAB/"StadiumHD_005A_GasHostJoin_001",R,R/"fastgltf/include",S,S/"NativeDraw",S/"NativeDraw/ShaderBridge")
    tool(["-std=gnu++20","-O1","-DNDEBUG","-shared","-DFASTGLTF_USE_64BIT_FLOAT=0","-DHD004_EXPLICIT_ROLE_CONTRACT=1","-DHD005_MATERIAL_MOTION_PROBE=1","-DHD005_GAS_DEPTH_OBSERVE=1",*["-I"+str(x) for x in inc],cpp,*[cache/n for n in ("libfastgltf.a","libfastgltf_simdjson.a","libfastgltf_simdutf.a")],"-ld3d11","-ld3dcompiler","-lwindowscodecs","-lole32","-luuid","-lbcrypt","-ldxguid","-o",so],TGT)
    (TGT/"Pin.json").write_text(json.dumps({**{x:sha(TGT/x) for x in ("native_audit.cpp","bio_maps.hpp","bio_shader.hpp","audit.dll")},"atlas_sha256":sha(raw),"baseline_dll":PIN}))

if __name__=="__main__":build()
