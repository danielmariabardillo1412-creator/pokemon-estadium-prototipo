from unittest import TestCase,main
from trace_shader_0005 import split_sample
from level_candidate_0005 import force
from join_texture_trace_0005 import calc
import numpy as np
class Trace(TestCase):
    def test_extract(self):
        t="baseTex.Sample(baseSampler,float2(f(a,b),g))"
        a=len("baseTex.Sample(baseSampler,")
        self.assertEqual(t[a:split_sample(t,a)],"float2(f(a,b),g)")
    def test_unclosed(self):
        with self.assertRaises(ValueError):split_sample("one(",3)
    def test_explicit_mip_nested(self):
        result=force("baseTex.Sample(baseSampler,float2(f(a,b),g));emTex.Sample(emSampler,uv);")
        self.assertEqual(result,"baseTex.SampleLevel(baseSampler,float2(f(a,b),g),0);emTex.SampleLevel(emSampler,uv,0);")
    def test_zero_texel_center(self):
        a=np.array([[[12,21,30,255],[240,226,128,255]]],dtype="u1")
        q=calc(a,np.array([.25,.5]))
        self.assertEqual(q["interpolate_before_decode"],[12,21,30])
        self.assertEqual(q["decode_before_interpolate"],[12,21,30])
    def test_half_texel_distinguishes_transfer(self):
        a=np.array([[[12,21,30,255],[240,226,128,255]]],dtype="u1")
        q=calc(a,np.array([.5,.5]))
        self.assertNotEqual(q["interpolate_before_decode"],q["decode_before_interpolate"])
    def test_repeat(self):
        a=np.array([[[12,21,30,255],[240,226,128,255]]],dtype="u1")
        self.assertEqual(calc(a,np.array([0,.5])),calc(a,np.array([1,.5])))
    def test_tap_weights(self):
        q=calc(np.ones((9,9,4),dtype="u1"),np.array([.186,.622]))
        self.assertAlmostEqual(sum(x["weight"] for x in q["taps"]),1.)
if __name__=="__main__":main()
