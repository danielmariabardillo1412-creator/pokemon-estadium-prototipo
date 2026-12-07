"""Read the actual HLSL base-texture coordinate and derivatives at each sample."""
from pathlib import Path
import os,json,shutil,sys,re
W=Path(__file__).parent
P=W.parent/"Stadium03C-0004"
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
sys.path[:0]=[str(P),str(B)]
import instrument_0003 as base
from instrument_0003 import one
from sample_frequency_0004 import per_sample
from run_audit_0003 import capture

MODES={"u":1,"v":2,"gradX":3,"gradY":4,"level":5,"gradSample":6,"lod":7}

def split_sample(s,start):
    depth=1
    for end in range(start,len(s)):
        if s[end]=="(":depth+=1
        if s[end]==")":
            depth-=1
            if depth==0:return end
    raise ValueError("unbalanced material expression")

def shader(s,after):
    a="baseTex.Sample(baseSampler,"
    lines=[]
    for mat in re.finditer(r"case (\d+)u: m=BioEval_",s):
        start=s.find(a,mat.end(),s.index("break;",mat.end()))
        if start<0:raise ValueError("unknown source sampling expression")
        start+=len(a); end=split_sample(s,start)
        lines.append(f"case {mat[1]}u: q={s[start:end]};break;")
    if not lines:raise ValueError("no shaders selected")
    post="v.rgb=lerp(v.rgb/12.92,pow((v.rgb+.055)/1.055,2.4),step(.04045,v.rgb));" if after else ""
    src="""float4 AuditPack(float f) {
      uint t=asuint(f);
      return float4(t&255,(t>>8)&255,(t>>16)&255,t>>24)/255.;
    }
    float4 AuditTrace(Out o){
      float2 q=-8;
      switch(auxPad1){"""+''.join(lines)+"""}
      float2 dx=ddx_fine(q),dy=ddy_fine(q);
      if(auxPad0==1u)return AuditPack(q.x);
      if(auxPad0==2u)return AuditPack(q.y);
      if(auxPad0==3u)return AuditPack(length(dx));
      if(auxPad0==4u)return AuditPack(length(dy));
      if(auxPad0==7u)return AuditPack(baseTex.CalculateLevelOfDetail(baseSampler,q));
      float4 v=auxPad0==5u?baseTex.SampleLevel(baseSampler,q,0):baseTex.SampleGrad(baseSampler,q,dx,dy);
      """+post+"""
      return float4(encode!=0?ToSrgb(v.rgb):v.rgb,v.a);
    }
    """
    s=one(s,"float4 BiochaoProbe(Out o,bool front)",src+"float4 BiochaoProbe(Out o,bool front)")
    return one(s,"{BioMatVal m=(BioMatVal)0;switch(auxPad1){","{return AuditTrace(o);BioMatVal m=(BioMatVal)0;switch(auxPad1){")

def build(d):
    root=W/"Trace"/f"{d:03}";root.mkdir(parents=True,exist_ok=False)
    initial=base.dll_source
    effective=d==10 # matches the attested factorial D; diagnostic only
    def patch(t):
        t=per_sample(initial(t))
        if effective:
            t=one(t,'desc.Format=srgb?DXGI_FORMAT_R8G8B8A8_UNORM_SRGB:DXGI_FORMAT_R8G8B8A8_UNORM;',
                         'desc.Format=DXGI_FORMAT_R8G8B8A8_UNORM;')
        mark="            c->UpdateSubresource(constants.Get(),0,nullptr,&gpu,0,0);"
        return one(t,mark,'''            if(const auto* chosen=std::getenv("PORT_HD_QA_TRACE_AXIS"))
                gpu.auxPad0=unsigned(std::atoi(chosen));
'''+mark)
    base.dll_source=patch
    loc=root/f"Build{d:03}"
    (loc/"Pin.json").write_text(json.dumps(base.build_dll(d,loc,shader_transform=lambda s:shader(s,effective))))
def run(d,mode):
    from compare_family import v
    source=W/"Trace"/f"{d:03}";root=W/"Trace"/mode
    root.mkdir(exist_ok=True)
    loc=root/f"Build{d:03}"
    shutil.copytree(source/f"Build{d:03}",loc)
    if not (root/"Host").exists():shutil.copytree(P/"Host",root/"Host")
    s=v.stage
    def stage(*a,**kw):
        e=s(*a,**kw);e["PORT_HD_QA_TRACE_AXIS"]=str(MODES[mode]);return e
    v.stage=stage
    # Alpha stores payload bytes rather than transparency in these modes.
    src=(B/"run_audit_0003.py").read_text().replace(" or not any(pixels[3::4])","")
    scope={"__name__":"trace_contract"};exec(compile(src,"trace_contract","exec"),scope)
    scope["capture"](d,"coverage",bundle=root)
if __name__=="__main__":
    d=int(sys.argv[1])
    if len(sys.argv)==2:build(d)
    else:run(d,sys.argv[2])
