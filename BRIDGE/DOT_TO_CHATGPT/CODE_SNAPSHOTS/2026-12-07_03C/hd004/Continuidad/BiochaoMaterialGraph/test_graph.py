"""Mutate copies of the manifest to prove unsupported cases are rejected."""
import copy,json,unittest
from compile_graph import DEFAULT,Graph
class Compatibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc=json.loads((DEFAULT/"MaterialSidecar.json").read_bytes())
        cls.eye=next(x for x in cls.doc["materials"] if x["name"]=="l_eye")
    def altered(self,n,field,v):
        m=copy.deepcopy(self.eye);r=next(x for x in m["nodes"] if x["name"]==n)
        r[field]=v
        return m
    def test_explicitly_empty_node(self):
        r=Graph(self.eye,self.doc).compile()
        self.assertEqual(len(r["texture_slots"]),3)
        self.assertNotIn("Image Texture.002",[x["node"] for x in r["texture_slots"]])
    def test_missing_packed_image_fails(self):
        with self.assertRaisesRegex(ValueError,"packed image"):
            Graph(self.altered("Image Texture.002","image","missing.png"),self.doc).compile()
    def test_unsupported_mix_fails(self):
        with self.assertRaisesRegex(ValueError,"unsupported color mix"):
            Graph(self.altered("Mix (Legacy)","blend_type","OVERLAY"),self.doc).compile()
    def test_unsupported_projection_fails(self):
        with self.assertRaisesRegex(ValueError,"unsupported texture projection"):
            Graph(self.altered("Image Texture","projection","SPHERE"),self.doc).compile()
    def test_duplicate_link_fails(self):
        m=copy.deepcopy(self.eye);m["links"].append(m["links"][0])
        with self.assertRaisesRegex(ValueError,"multi-link"):
            Graph(m,self.doc).compile()
if __name__=="__main__":unittest.main()
