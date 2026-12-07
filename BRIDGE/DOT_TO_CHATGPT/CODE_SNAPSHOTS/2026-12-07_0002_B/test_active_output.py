import copy
import unittest

from compile_graph import Graph


def node(name, kind, **kw):
    return dict(name=name, type=kind, mute=False, **kw)


def link(src, source, end, sink="Surface", target_id=None):
    return dict(source=[src, source, source], target=[end, target_id or sink, sink])


class Fixture(unittest.TestCase):
    def setUp(self):
        self.nodes = [node("out", "ShaderNodeOutputMaterial"),
                      node("p", "ShaderNodeBsdfPrincipled")]
        self.mat = dict(name="Fixture", nodes=self.nodes, links=[link("p","BSDF","out")],
                        render_method="DITHERED", cull=False)
        self.row = dict(outputs=[dict(name="out", target="ALL", active=True,
                                      links={"Surface":[["p","BSDF","BSDF"]]})],
                        selected={"CYCLES":"out","EEVEE":"out","ALL":"out"})
        self.contract = dict(schema="blender-rna-output-v1",blender_version=[5,1,2],
                             source_sha256="a"*64,materials={"Fixture":self.row},groups={})
        self.doc = dict(verified_contract={"output_contract": self.contract},
                        reference_target="CYCLES", source_sha256="a"*64,route_b_groups=True)

    def evaluate(self):
        class Probe(Graph):
            def principled(self,name):
                return {"closure":name}
        # Use the same sentinel in child Graph compilation.
        old = Graph.principled
        Graph.principled = Probe.principled
        try:
            return Graph(self.mat,self.doc).compile()["selected_output"]
        finally:
            Graph.principled = old

    def append(self,target="CYCLES",active=False,source=None):
        self.nodes.append(node("alt","ShaderNodeOutputMaterial"))
        links = {}
        if source:
            self.mat["links"].append(link(source,"BSDF","alt"))
            links["Surface"]=[[source,"BSDF","BSDF"]]
        self.row["outputs"].append(dict(name="alt",target=target,active=active,links=links))
        self.row["selected"]["CYCLES"]="alt"

    def test_single(self):
        self.assertEqual(self.evaluate()["final_bsdf"],"p")

    def test_target_specific_precedes_active_all(self):
        self.nodes.append(node("cycle","ShaderNodeBsdfPrincipled"))
        self.append(source="cycle")
        self.assertEqual(self.evaluate()["final_bsdf"],"cycle")
        self.assertFalse(self.evaluate()["active"])

    def test_empty_active_not_replaced(self):
        self.append()
        with self.assertRaisesRegex(ValueError,"Surface empty"):
            self.evaluate()

    def test_other_active_not_replaced(self):
        self.nodes.append(node("unsupported","ShaderNodeBsdfDiffuse"))
        self.append(source="unsupported")
        with self.assertRaisesRegex(ValueError,"ShaderNodeBsdfDiffuse"):
            self.evaluate()

    def test_ambiguous_same_target(self):
        self.row["outputs"][0].update(target="CYCLES",active=False)
        self.append(source="p")
        with self.assertRaisesRegex(ValueError,"ambiguous output"):
            self.evaluate()

    def test_none_for_cycles(self):
        self.row["outputs"][0]["target"]="EEVEE"
        self.row["selected"]["CYCLES"]=None
        with self.assertRaisesRegex(ValueError,"no output for profile"):
            self.evaluate()

    def group(self):
        self.nodes.append(node("instance","ShaderNodeGroup",group="G"))
        self.doc["groups"]={"G":dict(nodes=[node("one","NodeGroupOutput"),
                                                  node("two","NodeGroupOutput"),
                                                  node("p","ShaderNodeBsdfPrincipled")],
                                      links=[link("p","BSDF","two",sink="Shader",target_id="Shader")])}
        self.contract["groups"]={"G":{"one":False,"two":True}}
        self.mat["links"]=[link("instance","Shader","out")]
        self.row["outputs"][0]["links"]={"Surface":[["instance","Shader","Shader"]]}

    def test_valid_group(self):
        self.group()
        self.assertEqual(self.evaluate()["group_output"],"two")

    def test_group_not_unambiguous(self):
        self.group()
        self.contract["groups"]["G"]["one"]=True
        with self.assertRaisesRegex(ValueError,"ambiguous shader group"):
            self.evaluate()

    def test_group_in_inactive_output(self):
        self.group()
        self.append()
        with self.assertRaisesRegex(ValueError,"Surface empty"):
            self.evaluate()

    def test_group_mismatch(self):
        self.group()
        self.contract["groups"].clear()
        with self.assertRaisesRegex(ValueError,"missing shader group"):
            self.evaluate()

    def test_volume(self):
        self.row["outputs"][0]["links"]["Volume"]=[["p","BSDF","BSDF"]]
        with self.assertRaisesRegex(ValueError,"additional output closure"):
            self.evaluate()

    def test_old_contract_fails_closed(self):
        self.doc["verified_contract"]={}
        with self.assertRaisesRegex(ValueError,"stale"):
            self.evaluate()

    def test_rna_surface_disagrees(self):
        self.row["outputs"][0]["links"]["Surface"]=[["other","BSDF","BSDF"]]
        with self.assertRaisesRegex(ValueError,"link mismatch"):
            self.evaluate()


if __name__ == "__main__":
    unittest.main()
