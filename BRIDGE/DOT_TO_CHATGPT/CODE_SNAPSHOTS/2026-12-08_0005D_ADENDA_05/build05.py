"""Build only isolated diagnostic programs, preserving audited runtime source and DLLs."""
import os,sys,json
from pathlib import Path
C=Path(__file__).parent
A=C.parent/"Stadium03C-0005D-Adenda04"
sys.path.insert(0,str(Path(os.environ["TEMP"])/"Stadium03C-0003"))
from instrument_0003 import one, tool, sha, read, ED, TOOLS
def build(which,src):
 o=C/which
 o.mkdir()
 exe=o/"audit.exe";cpp=o/"source.cpp";cpp.write_text(src)
 tool(["-std=c++20","-O1",*(["-municode"] if which!="Caps" else []),"-I"+str(ED/"DiversePreview/scene"),"-I"+str(C),"-I"+str(A),"-I"+str(C.parent/"Stadium03C-0004"),
      cpp,"-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],o)
 (o/"Pin.json").write_text(json.dumps(dict(host=sha(exe),source=sha(cpp),reader=sha(A/"a04_readers.hpp"),compiler=sha(TOOLS/"clang++.exe"))))
c=A/"Host/host_experiment.cpp"
s=c.read_text()
assert sha(c)==read(A/"Host/Pin.json")["new_source"]
if sys.argv[1]=="Caps":build("Caps",(C/"capabilities05.cpp").read_text())
elif sys.argv[1]=="Views":
 assert '(y*desc.Width+x)*4]' in (A/"a04_readers.hpp").read_text()
 q=(A/"a04_readers.hpp").read_text()
 q=one(q,'   auto samples=reader.fetch(rc.Get(),rz.Get());' if '   auto samples=reader.fetch(rc.Get(),rz.Get());' in q else '  auto samples=reader.fetch(rc.Get(),rz.Get());','''  auto samples=reader.fetch(rc.Get(),rz.Get());
  if(std::getenv("PORT_QA05_DUMP")!=nullptr){
   std::ofstream all(base.string()+".samples",std::ios::binary);
   all.write(reinterpret_cast<const char*>(samples.data()),samples.size()*sizeof(qa4::Record));
   if(!all)throw std::runtime_error("full sample read failed");
  }''')
 (C/"reader_views.hpp").write_text(q)
 s=one(s,'#include "a04_readers.hpp"','#include "reader_views.hpp"')
 s=one(s,"t.Format=DXGI_FORMAT_R8G8B8A8_UNORM;t.BindFlags=D3D11_BIND_RENDER_TARGET;",
 "t.Format=DXGI_FORMAT_R8G8B8A8_UNORM;t.BindFlags=D3D11_BIND_RENDER_TARGET;if(std::getenv(\"PORT_QA05_COLOR_SRV\"))t.BindFlags|=D3D11_BIND_SHADER_RESOURCE;")
 build("Views",s)
