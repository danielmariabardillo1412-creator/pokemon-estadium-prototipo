"""Build a separate DX11 catalog diagnostic host; no build/run on import.

Same CLI and input contract as catalog except PORT_HD_QA_FRAME_FIT can hold
'dex scale tx ty tz' from preview_frame_fit.py for one bind-pose actor.
Leave the original host and renderer DLL unchanged.
"""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
from prepare_matched_reference import sha
HEADER='''void qaFit(Scene& actor) {
    const char* text=std::getenv("PORT_HD_QA_FRAME_FIT");
    if(!text)return;
    std::istringstream ss(text);
    ss.imbue(std::locale::classic());
    unsigned species=0;
    float scale=0,x=0,y=0,z=0;
    std::string extra;
    if(!(ss>>species>>scale>>x>>y>>z)||(ss>>extra)||species!=actor.dex||
        !std::isfinite(scale)||scale<1e-6f||scale>1e3f||
        !std::isfinite(x)||!std::isfinite(y)||!std::isfinite(z))
        throw std::runtime_error("invalid single-actor fit");
    actor.scale=scale;actor.tx=x;actor.ty=y;actor.tz=z;
}
'''
def build(out):
    base=Path("F:/StadionLab/StadiumHD_Biochao_Audit").resolve()
    src=base/"DX11_Batch/host.cpp"
    out=out.resolve()
    if not out.is_relative_to(base/"Phase03C/MatchedReference") or out.exists():
        raise ValueError("use a fresh experimental directory")
    s=src.read_text(encoding="utf-8-sig")
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:raise ValueError("incompatible host snapshot")
        s=s.replace(old,new)
    once("#include <stdexcept>","#include <stdexcept>\n#include <sstream>")
    once("int wmain(int argc",HEADER+"\nint wmain(int argc")
    once("actor.tz=-x*std::sin(rad)+z*std::cos(rad);","""actor.tz=-x*std::sin(rad)+z*std::cos(rad);
                if(std::getenv("PORT_HD_QA_FRAME_FIT")&&(n!=1||role||fraction||xSep||zSep))
                    throw std::runtime_error("fit is bind-pose only");
                qaFit(actor);""")
    out.mkdir()
    code=out/"host_fitted.cpp";code.write_text(s,encoding="utf-8")
    exe=out/"StadiumHDSceneCatalogFitted.exe"
    tools=Path("F:/StadionLab/msys64/clang64/bin")
    include=Path("F:/StadionLab/StadiumHD_005A_EditorLive_004/DiversePreview/scene")
    cmd=[str(tools/"clang++.exe"),"-std=c++20","-O1","-municode","-I"+str(include),str(code),
         "-ld3d11","-ldxgi","-ldxguid","-o",str(exe)]
    subprocess.run(cmd,env=dict(os.environ,PATH=str(tools)+os.pathsep+os.environ.get("PATH","")),
                   check=True,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    (out/"Build.json").write_text(json.dumps(dict(baseline_source_sha=sha(src),
        source_sha=sha(code),exe_sha=sha(exe),scope="build only, experimental framing; unverified on GPU"),indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
