"""Build the A1 observer inside a new copy of the exact 07/A2 hook; never touch production."""
from pathlib import Path
C=Path(__file__).parent
A=C.parent/"Stadium03C-0005D-Adenda07/A"
s=(A/"build_geom07.py").read_text()
s=s.replace("P=C.parent.parent","P=C.parent")
s=s.replace('s=s[:pos]+\'#include "geom07.hpp"\\n\'+s[pos:]','s=s[:pos]+\'#include "geom07.hpp"\\n#include "depth08.hpp"\\n\'+s[pos:]')
needle='auto gs=Shader("QA07Pass","gs_5_0");qa07::draw(c,gs.Get(),p.count,gpu.auxPad1);'
assert s.count(needle)==1
s=s.replace(needle,'''auto gs=Shader("QA07Pass","gs_5_0");
                    auto before=qa08::observe(c,Shader("QA08Pre","ps_5_0").Get(),gs.Get(),p.count,gpu.auxPad1);
                    qa07::draw(c,gs.Get(),p.count,gpu.auxPad1);
                    qa07::dump(c,dev,before.Get(),p.count/3*4*32,std::filesystem::path(std::getenv("PORT_QA07_SO_DIR"))/"pre.private");'''.replace("qa07::dump(c,dev,", "Microsoft::WRL::ComPtr<ID3D11Device> qdev; c->GetDevice(qdev.GetAddressOf()); qa07::dump(c,qdev.Get(),"))
ns={"__file__":__file__,"__name__":"qa08build"}
exec(s,ns)
ns["gs"]+=(C/"depth08.hlsl").read_text()
ns["build"]("011")

