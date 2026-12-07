import copy
import unittest
from compile_graph import Graph, E, H

def node(name, ty, inputs=(), **kw):
    return dict(name=name,type=ty,mute=False,inputs=[dict(name=n,id=i,value=v,enabled=True,linked=False) for n,i,v in inputs],**kw)

def link(a, aid, al, b, bid, bl):
    return dict(source=[a,aid,al],target=[b,bid,bl])

class GroupTests(unittest.TestCase):
    def setUp(self):
        self.m=dict(name="a",render_method="DITHERED",cull=False,
          nodes=[node("Output","ShaderNodeOutputMaterial"),node("Group","ShaderNodeGroup",[
              ("Renamed color","Input_7",[.1,.2,.3,1]),("Unrelated","Input_3",[1,0,0,1])],group="Body")],
          links=[link("Group","Output_8","Shader","Output","Surface","Surface")])
        self.doc=dict(route_b_groups=True,groups={"Body":dict(
          nodes=[node("In","NodeGroupInput"),node("Out","NodeGroupOutput"),
            node("P","ShaderNodeBsdfPrincipled",[("Alpha","Alpha",1.),("Normal","Normal",[0.,0.,0.]),("Emission Strength","E",0.)])],
          links=[link("In","Input_7","Former label","P","Base Color","Base Color"),
            link("P","BSDF","BSDF","Out","Output_8","Output renamed")])})
    def test_binds_by_identifier_not_saved_label(self):
        q=Graph(self.m,self.doc).compile()
        self.assertEqual(E(q["base"],[]),[.1,.2,.3,1])
    def test_wrong_output_id_rejected(self):
        self.m["links"][0]["source"][1]="Output_9"
        with self.assertRaisesRegex(ValueError,"unresolved shader group closure"):
            Graph(self.m,self.doc).compile()
    def test_ambiguous_closure_rejected(self):
        self.doc["groups"]["Body"]["nodes"].append(node("Out2","NodeGroupOutput"))
        with self.assertRaisesRegex(ValueError,"ambiguous shader group output"):
            Graph(self.m,self.doc).compile()
    def test_ocio_luma_only_for_color_with_verified_profile(self):
        q=Graph(self.m,self.doc)
        with self.assertRaisesRegex(ValueError,"unauthenticated"):
            q.scalar(("v",[1.,0.,0.,.9]))
        self.doc["verified_ocio_luma"]=[.2126,.7152,.0722]
        for ch,ref in enumerate(self.doc["verified_ocio_luma"]):
            rgb=[float(i==ch) for i in range(3)]
            ast=q.scalar(("v",rgb+[.9]))
            self.assertAlmostEqual(E(ast,[]),ref)
            self.assertIn("dot(",H(ast))
        with self.assertRaisesRegex(ValueError,"unsupported non-color"):
            q.scalar(("v",[1.,0.,0.]))
    def test_legacy_defaults_unchanged(self):
        self.doc["route_b_groups"]=False
        with self.assertRaisesRegex(ValueError,"no unique BSDF"):
            Graph(self.m,self.doc).compile()
if __name__=="__main__":unittest.main()
