import os,sys,json
from pathlib import Path
C=Path(__file__).parent
sys.path.insert(0,str(Path(os.environ["TEMP"])/"Stadium03C-0003"))
from instrument_0003 import one, tool, sha, ED
s=(C/"Host/host_experiment.cpp").read_text()
s=one(s,"int wmain(int argc,wchar_t**argv){",'#include "fixture04.inc"\nint wmain(int argc,wchar_t**argv){\n    if(argc==6&&std::wstring(argv[1])==L"--fixture"){try{ return fixture04(argv[2],fs::path(argv[3]).string(),fs::path(argv[4]).string(),std::wstring(argv[5])==L"warp"); }catch(const std::exception& e){std::cerr<<e.what();return 88;}}')
o=C/"Fixture";o.mkdir(exist_ok=True)
cpp=o/"fixture_host.cpp";cpp.write_text(s,encoding="utf-8")
exe=o/"audit.exe"
tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),"-I"+str(C),"-I"+str(C.parent/"Stadium03C-0004"),cpp,"-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],o)
(o/"Pin.json").write_text(json.dumps(dict(host=sha(exe),source=sha(cpp),fixture=sha(C/"fixture04.inc"),header=sha(C/"a04_readers.hpp"))))
