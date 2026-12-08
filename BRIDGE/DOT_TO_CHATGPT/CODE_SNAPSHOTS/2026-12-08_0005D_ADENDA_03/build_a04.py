import os,sys,json,shutil,hashlib
from pathlib import Path
C=Path(__file__).parent
P=C.parent
sys.path.insert(0,str(Path(os.environ["TEMP"])/"Stadium03C-0003"))
from instrument_0003 import one, tool, sha, read, ED
old=P/"Stadium03C-0005D-Adenda02"
import hashlib
tag=hashlib.sha256(b"original").hexdigest()[:16]
hist=old/"010"/f"Run-{tag}-0"
j=read(hist/"010-coverage/Receipt.json")
src=hist/"Host/host_samples.cpp"
assert sha(src)==j["pins"]["host_source"] and sha(hist/"Host/audit.exe")==j["pins"]["host"]
header=P/"Stadium03C-0004/msaa_readback_0004.hpp"
assert sha(header)==j["pins"]["readback"]
s=src.read_text(encoding="utf-8-sig")
s=one(s,'#include "msaa_readback_0004.hpp"','#include "a04_readers.hpp"')
start=s.index('            s.resolve();s.capture(dir/(label+".before.ppm"));')
end=s.index('            receipt<<label',start)
s=s[:start]+'''            const auto* mode=std::getenv("PORT_QA_MSAA_MODE");
            if(!mode)throw std::runtime_error("missing audit mode");
            a04::describe(s.display.Get(),"display resolve");
            D3D11_RENDER_TARGET_VIEW_DESC rv{};s.rt->GetDesc(&rv);
            D3D11_DEPTH_STENCIL_VIEW_DESC zv{};s.gasDs->GetDesc(&zv);
            std::cerr<<"[views] RTV "<<rv.Format<<" "<<rv.ViewDimension<<" DSV "<<zv.Format<<" "<<zv.ViewDimension<<" flags "<<zv.Flags<<"\\n";
            a04::probe(s.d.Get(),s.c.Get(),s.color.Get(),s.gasDepth.Get(),samples,dir/label,mode,
                a==10?430:322,a==10?396:288,[&]{s.resolve();},[&]{s.capture(dir/(label+".before.ppm"));});
            const auto pixels=s.capture(dir/(label+".ppm"));
'''+s[end:]
o=C/"Host";o.mkdir(exist_ok=True)
cpp=o/"host_experiment.cpp";cpp.write_text(s,encoding="utf-8")
exe=o/"audit.exe"
args=["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),"-I"+str(C),"-I"+str(header.parent),cpp,"-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe]
tool(args,o)
(o/"Pin.json").write_text(json.dumps(dict(old=j["pins"],new_source=sha(cpp),new_host=sha(exe),new_header=sha(C/"a04_readers.hpp")),indent=2))
