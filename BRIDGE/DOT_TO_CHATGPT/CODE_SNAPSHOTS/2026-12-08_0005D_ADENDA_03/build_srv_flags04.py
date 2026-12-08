"""Single-factor texture flag control: 2x2 color/depth SRV bind flags."""
import json,sys,os
from pathlib import Path
C=Path(__file__).parent
sys.path.insert(0,str(Path(os.environ["TEMP"])/"Stadium03C-0003"))
from instrument_0003 import one,tool,sha,ED
for variant in ("Color","Depth"):
 s=(C/"Host/host_experiment.cpp").read_text()
 if variant=="Color":
  s=one(s,"t.Format=DXGI_FORMAT_R8G8B8A8_UNORM;t.BindFlags=D3D11_BIND_RENDER_TARGET;","t.Format=DXGI_FORMAT_R8G8B8A8_UNORM;t.BindFlags=D3D11_BIND_RENDER_TARGET|D3D11_BIND_SHADER_RESOURCE;")
 else:
  s=one(s,"t.Format=DXGI_FORMAT_R32G8X24_TYPELESS;\n        D3D11_DEPTH_STENCIL_VIEW_DESC gasView", "t.Format=DXGI_FORMAT_R32G8X24_TYPELESS;t.BindFlags|=D3D11_BIND_SHADER_RESOURCE;\n        D3D11_DEPTH_STENCIL_VIEW_DESC gasView")
 o=C/f"Host{variant}";o.mkdir()
 cpp=o/"host_experiment.cpp";cpp.write_text(s)
 exe=o/"audit.exe"
 tool(["-std=c++20","-O1","-municode","-I"+str(ED/"DiversePreview/scene"),"-I"+str(C),"-I"+str(C.parent/"Stadium03C-0004"),cpp,"-ld3d11","-ld3dcompiler","-ldxgi","-ldxguid","-o",exe],o)
 (o/"Pin.json").write_text(json.dumps(dict(old_sha=sha(C/"Host/audit.exe"),new_host=sha(exe),new_source=sha(cpp),new_header=sha(C/"a04_readers.hpp"))))
