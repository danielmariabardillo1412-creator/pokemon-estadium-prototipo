"""Depth-only lab candidate: keep the original sample shader; compare tie policies in one DLL per species."""
import sys,os,shutil,json
from pathlib import Path
C=Path(__file__).parent
B=C.parent/'Stadium03C-0005B'
sys.path.insert(0,str(B))
from focal_probe import AUD,one,read,sha,base,per_sample,capture,shader_profile
D=C/'DepthCandidate'
D.mkdir(exist_ok=True)
def build(d):
    original=base.dll_source
    def patch(t):
        t=per_sample(original(t))
        if d==10:
            t=one(t,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
                  'desc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;')
        mark='            Check(d->CreateDepthStencilState(&st.depth,g.depth.GetAddressOf()),"depth");'
        return one(t,mark,'''            if(const auto* mode=std::getenv("PORT_HD_QA_DEPTH_TIES")) {
                if(std::string_view(mode)=="first"){
                    if (st.depth.DepthEnable && st.depth.DepthFunc==D3D11_COMPARISON_LESS_EQUAL
                        && st.depth.DepthWriteMask==D3D11_DEPTH_WRITE_MASK_ALL)
                        st.depth.DepthFunc=D3D11_COMPARISON_LESS;
                }else if(std::string_view(mode)!="last")throw std::runtime_error("invalid QA tie selector");
            }
'''+mark)
    base.dll_source=patch
    p=D/f'Build{d:03}'
    try:
        pin=base.build_dll(d,p,shader_transform=shader_profile if d==10 else None)
        (p/'Pin.json').write_text(json.dumps(pin))
    finally:base.dll_source=original
def run(d,name,mode):
    from compare_family import v
    rt=D/name;rt.mkdir(exist_ok=True)
    if not (rt/'Host').exists():shutil.copytree(AUD/'Host',rt/'Host')
    shutil.copytree(D/f'Build{d:03}',rt/f'Build{d:03}')
    stage=v.stage
    def wrap(*a,**kw):
        e=stage(*a,**kw);e['PORT_HD_QA_DEPTH_TIES']=mode;return e
    v.stage=wrap
    try:capture(d,'coverage',bundle=rt)
    finally:v.stage=stage
if __name__=='__main__':
    d=int(sys.argv[1]);assert d in (10,11,98)
    if sys.argv[2]=='build':build(d)
    else:
        for i,k in enumerate(['last','first','last','first']):run(d,f'Run{i}',k)

