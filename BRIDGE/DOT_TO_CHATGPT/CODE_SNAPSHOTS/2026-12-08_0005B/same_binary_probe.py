from pathlib import Path
import os,json,shutil,sys
ROOT=Path(__file__).parent
PREV=ROOT.parent/"Stadium03C-0005"
AUD=ROOT.parent/"Stadium03C-0004"
BASE=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path[:0]=[str(PREV),str(AUD),str(BASE)]
import instrument_0003 as base
from instrument_0003 import one,read,sha
from sample_frequency_0004 import per_sample
from level_candidate_0005 import force
from trace_shader_0005 import split_sample
from run_audit_0003 import capture

def build():
    if not read(PREV/"Body00/Basis.json")["preflight_points"]:raise ValueError("no prior texture evidence")
    load=base.dll_source
    def patch(t):
        s=per_sample(load(t))
        mark='                if(g.args.auxPad1) {\n                    const auto BioMap='
        s=one(s,mark,'''                if(g.args.auxPad1) {
                    const auto* toggle=std::getenv("PORT_HD_QA_RUNTIME_FILTER");
                    if(!toggle||(std::string_view(toggle)!="stock"&&std::string_view(toggle)!="encoded"))
                        throw std::runtime_error("invalid experimental run profile");
                    const bool encoded=g.args.auxPad1==1u&&std::string_view(toggle)=="encoded";
                    g.args.auxPad0=encoded?9005u:0u;
                    const auto BioMap=''')
        return one(s,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
              'desc.Format=(srgb&&!(encoded&&slot==0u))?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;')
    def ps(text):
        text=force(text)
        start=text.index("case 1u: m=BioEval_Body00(")+len("case 1u: m=BioEval_Body00(")
        end=split_sample(text,start)
        text=text[:start]+"Body00Transfer("+text[start:end]+")"+text[end:]
        mark="float4 BiochaoProbe("
        return one(text,mark,"""float4 Body00Transfer(float4 x){
      if(auxPad0==9005u) x.rgb=lerp(x.rgb/12.92,pow((x.rgb+.055)/1.055,2.4),step(.04045,x.rgb));
      return x;
    }
"""+mark)
    base.dll_source=patch
    p=ROOT/"Binary"
    pin=base.build_dll(98,p,shader_transform=ps)
    (p/"Pin.json").write_text(json.dumps(pin))
def run(name,mode):
    from compare_family import v
    rt=ROOT/name;rt.mkdir()
    shutil.copytree(AUD/"Host",rt/"Host")
    shutil.copytree(ROOT/"Binary",rt/"Build098")
    pin=read(rt/"Build098/Pin.json")
    if sha(rt/"Build098/audit.dll")!=pin["dll"]:raise ValueError("DLL changed")
    old=v.stage
    def inject(*a,**k):
        e=old(*a,**k);e["PORT_HD_QA_RUNTIME_FILTER"]=mode;return e
    v.stage=inject
    capture(98,"coverage",bundle=rt)
if __name__=="__main__":
    if len(sys.argv)==1:build()
    else:run(sys.argv[1],sys.argv[2])
