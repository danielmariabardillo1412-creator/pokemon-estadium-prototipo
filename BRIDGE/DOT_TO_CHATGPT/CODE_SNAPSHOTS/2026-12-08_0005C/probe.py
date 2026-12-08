import re,json,sys,shutil
from pathlib import Path
C=Path(__file__).parent
B=C.parent/'Stadium03C-0005B'
sys.path.insert(0,str(B))
import same_binary_probe as same
from focal_probe import one,sha,read,ED,AUD,tool,split_sample
def build_dll():
    same.ROOT=C
    base=same.base
    real=base.build_dll
    form='float4 PS_QA_Sample(SampleInput i,bool front:SV_IsFrontFace,uint sid:SV_SampleIndex):SV_Target'
    def build(d,p,shader_transform):
        so=base.dll_source
        def dx(t):
            t=so(t)
            t=one(t,form,'struct ProbeOut{float4 c:SV_Target0;float4 info:SV_Target1;};\nProbeOut PS_QA_Sample(SampleInput i,uint tri:SV_PrimitiveID,bool front:SV_IsFrontFace,uint sid:SV_SampleIndex)')
            return one(t,' return PS(o,front);\n}\nfloat4 PS_Centroid',' ProbeOut r; r.c=PS(o,front); r.info=float4(ProbeUV(o),float(tri),float(auxPad1)); return r;\n}\nfloat4 PS_Centroid')
        base.dll_source=dx
        def hlsl(t):
            t=shader_transform(t); lines=[]
            token='baseTex.SampleLevel(baseSampler,'
            for m in re.finditer(r'case (\d+)u: m=BioEval_',t):
                limit=t.index('break;',m.end()); a=t.find(token,m.end(),limit)+len(token)
                if a<len(token):raise ValueError('no forced option')
                expr=t[a:split_sample(t,a)]
                if expr.endswith(',0') or expr.endswith(',0.0'): expr=expr.rsplit(',',1)[0]
                lines.append(f'case {m[1]}u:return {expr};')
            src='float2 ProbeUV(Out o){switch(auxPad1){'+''.join(lines)+'default:return -1;}}\n'
            return one(t,'float4 BiochaoProbe(',src+'float4 BiochaoProbe(')
        return real(d,p,shader_transform=hlsl)
    base.build_dll=build
    same.build()
def build_host():
    q=B/'MrtHost'; source=q/'host_mrt.cpp'
    pin=read(q/'Pin.json')
    assert sha(source)==pin['host_source']
    s=source.read_text()
    s=s.replace('j<2','j<1')
    s=one(s,'s.c->OMSetRenderTargets(3,outputs,s.gasDs.Get());','s.c->OMSetRenderTargets(std::getenv("PORT_HD_QA_MRT")?2:1,outputs,s.gasDs.Get());')
    s=one(s,'const unsigned x=a==10?430u:322u,y=a==10?396u:288u;', 'if(!std::getenv("PORT_HD_QA_MRT")) break;')
    loci=read(C/'Loci.json')
    expr=' '.join('if(label=="'+k+'"){'+''.join('foc.write(reinterpret_cast<const char*>(data.data()+%d),sizeof(qaf::Record));'%((r['y']*900+r['x'])*4+r['sample']) for r in v)+'}' for k,v in loci.items())
    s=one(s,'foc.write(reinterpret_cast<const char*>(data.data()+(y*900+x)*4),4*sizeof(qaf::Record));',expr)
    root=C/'Host';root.mkdir();cpp=root/'host_probe.cpp';cpp.write_text(s)
    exe=root/'audit.exe'
    tool(['-std=c++20','-O1','-municode','-I'+str(ED/'DiversePreview/scene'),'-I'+str(AUD),'-I'+str(B),cpp,'-ld3d11','-ld3dcompiler','-ldxgi','-ldxguid','-o',exe],root)
    (root/'Pin.json').write_text(json.dumps(dict(host_source_before=sha(source),host_source=sha(cpp),host=sha(exe))))
def run(name,mode,mrt):
    from compare_family import v
    rt=C/name;rt.mkdir()
    shutil.copytree(C/'Host',rt/'Host')
    shutil.copytree(C/'Binary',rt/'Build098')
    stage=v.stage
    def add(*a,**kw):
        e=stage(*a,**kw);e['PORT_HD_QA_RUNTIME_FILTER']=mode
        if mrt:e['PORT_HD_QA_MRT']='on'
        return e
    v.stage=add
    try:same.capture(98,'coverage',bundle=rt)
    finally:v.stage=stage
if __name__=='__main__':
    if sys.argv[1]=='build':
        build_host()
        build_dll()
    else:
        for i,k in enumerate(['stock','encoded','stock','encoded','stock','encoded']):
            run(f'Run{i}',k,i>=2)

