import unittest
from compile_graph import E,H
from uv_program import hlsl

class Operations(unittest.TestCase):
    def test_rgba_mix_interpolates_alpha(self):
        a,b=("v",[0.,.2,.4,.3]),("v",[1.,.6,0.,.7])
        r=("mix_rgba",("f",.25),a,b,True,False)
        self.assertAlmostEqual(E(r,[])[3],.4)
        self.assertIn("lerp(",H(r))
    def test_factor_and_result_clamps_are_different(self):
        a,b=("v",[0.,0.,0.,.1]),("v",[.8,.5,.4,.7])
        self.assertEqual(E(("mix_rgba",("f",2.),a,b,True,False),[]),b[1])
        self.assertEqual(E(("mix_rgba",("f",2.),a,b,False,True),[]),[1,1,.8,1])
    def test_uv_orientation_and_mapping_order(self):
        p=[["ping",["affine",["uv",0],2.0,0.5],1,False],["affine",["uv",1],4,0]]
        s=hlsl(p)
        self.assertIn("BioPing((o.uv0.x*",s)
        self.assertIn(",1.0-((1.0-o.uv0.y)*",s)

if __name__=="__main__":unittest.main()
