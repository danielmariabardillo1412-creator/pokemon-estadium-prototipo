"""Control three sampler instructions within the same invocation, sharing exact UV."""
import trace_shader_0005 as tr
from trace_shader_0005 import *
orig=tr.shader
def dual(t,after):
    t=orig(t,after)
    marker="      float4 v=auxPad0==5u?"
    body="""      if(auxPad0==8u){
       float3 a=float3(baseTex.Sample(baseSampler,q).r,baseTex.SampleLevel(baseSampler,q,0).r,baseTex.SampleGrad(baseSampler,q,dx,dy).r);
       return float4("""+("a" if after else "ToSrgb(a)")+""",1);
      }
"""
    return one(t,marker,body+marker)
if __name__=="__main__":
    d=int(sys.argv[1])
    tr.shader=dual
    tr.W=W/"SameInvocation"; tr.W.mkdir(exist_ok=True)
    tr.MODES["same"]=8
    if len(sys.argv)==2:tr.build(d)
    else:tr.run(d,"same")
