"""Isolated image of draw program and draw-local triangle ID, before resolve."""
import json,os,shutil,sys
from pathlib import Path
W=Path(__file__).parent
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path.insert(0,str(B))
import instrument_0003 as base
from instrument_0003 import one
def main(d):
    from run_audit_0003 import capture
    target=W/"Id4";target.mkdir(exist_ok=True)
    if not (target/"Host").exists():shutil.copytree(W/"Host",target/"Host")
    patch=base.dll_source
    def variant(text):
        s=patch(text)
        mark="float4 PS_AuditGeometry(Out o)"
        s=one(s,mark,"""float4 PS_QA_Triangle(Out o,uint id:SV_PrimitiveID):SV_Target {
 return float4(auxPad1,id&255u,(id>>8)&255u,255)/255.0;
}
"""+mark)
        return one(s,'?"PS_AuditId":"PS"),"ps_4_0")','?"PS_AuditId":"PS_QA_Triangle"),"ps_5_0")')
    base.dll_source=variant
    loc=target/f"Build{d:03}"
    (loc/"Pin.json").write_text(json.dumps(base.build_dll(d,loc)))
    capture(d,"coverage",bundle=target)
if __name__=="__main__":main(int(sys.argv[1]))
