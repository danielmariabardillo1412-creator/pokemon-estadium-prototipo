"""Fixed hardware offsets as signed sixteenths; alternative to EvaluateAttributeAtSample."""
import sys
import level_candidate_0005 as lc
from level_candidate_0005 import *
from sample_frequency_0004 import per_sample as p0
def snapped(s):
    out=p0(s)
    a=' Out o; o.p=i.p; o.uv0=EvaluateAttributeAtSample(i.uv0,sid); o.uv1=EvaluateAttributeAtSample(i.uv1,sid);'
    b=''' const int2 pos[4]={int2(-2,-6),int2(6,-2),int2(-6,2),int2(2,6)};
 Out o; o.p=i.p; o.uv0=EvaluateAttributeSnapped(i.uv0,pos[sid]); o.uv1=EvaluateAttributeSnapped(i.uv1,pos[sid]);'''
    return one(out,a,b)
if __name__=="__main__":
    # Use isolated subdirectory; reusing the otherwise identical LOD-0 candidate.
    lc.W=W/"Snapped";lc.W.mkdir(exist_ok=True)
    lc.per_sample=snapped
    lc.main(int(sys.argv[1]))
