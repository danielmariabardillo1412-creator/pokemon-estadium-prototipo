import copy
import unittest
import numpy as np
from coverage_uv_0002 import audit, matching


class Fixtures(unittest.TestCase):
    def setUp(self):
        p=np.array([[0,0,0],[1,0,0],[0,1,0]],dtype="<f4")
        u=np.array([[0,0],[1,0],[0,1]],dtype="<f4")
        ind=np.array([0,1,2],dtype="<u2")
        self.data=p.tobytes()+u.tobytes()+ind.tobytes()
        self.g=dict(nodes=[dict(name="mesh",mesh=0,skin=0)],scenes=[dict(nodes=[0])],
                    meshes=[dict(primitives=[dict(material=0,attributes=dict(POSITION=0,TEXCOORD_0=1),
                                                   indices=2)])],
                    materials=[dict(name="m")],buffers=[dict(byteLength=len(self.data))],
                    bufferViews=[dict(buffer=0,byteOffset=0,byteLength=36),
                                 dict(buffer=0,byteOffset=36,byteLength=24),
                                 dict(buffer=0,byteOffset=60,byteLength=6)],
                    accessors=[dict(bufferView=0,componentType=5126,count=3,type="VEC3"),
                               dict(bufferView=1,componentType=5126,count=3,type="VEC2"),
                               dict(bufferView=2,componentType=5123,count=3,type="SCALAR")])
        self.obj=dict(world=[[0,0,0],[1,0,0],[0,0,1]],triangles=[[0,1,2]],
                      materials=["m"],layers={"paint":dict(active_render=True,
                         coordinates=[[0,1],[1,1],[0,0]],triangle_loops=[[0,1,2]])})
        self.w=dict(objects={"mesh":{"original":self.obj}})
        self.prim=self.g["meshes"][0]["primitives"][0]

    def result(self,binding=None):
        return audit(self.w,self.g,memoryview(self.data),binding,discover=getattr(self,"discover",False))

    def has(self,state):
        self.assertIn(state,[x["status"] for x in self.result()["rows"]])

    def test_exact_and_axis_flip(self):
        self.assertTrue(self.result()["coverage_complete"])
        self.assertEqual(self.result()["source_triangles_verified"],1)

    def test_missing_object(self):
        self.w["objects"]["absent"]={"original":copy.deepcopy(self.obj)}
        self.has("missing_in_glb")
        self.assertFalse(self.result()["coverage_complete"])

    def test_duplicate_node(self):
        self.g["nodes"].append(dict(self.g["nodes"][0]))
        self.g["scenes"][0]["nodes"].append(1)
        self.has("duplicate_glb_node")

    def test_unreachable_mesh(self):
        self.g["scenes"][0]["nodes"]=[]
        self.has("missing_in_glb")
        self.has("explicitly_excluded")

    def test_material_wrong(self):
        self.obj["materials"]=["other"]
        self.has("material_assignment_mismatch")

    def test_wrong_uv(self):
        self.obj["layers"]["paint"]["coordinates"][1]=[.5,.5]
        self.has("triangle_mismatch")

    def test_uv1_explicit(self):
        self.prim["attributes"]["TEXCOORD_1"]=self.prim["attributes"].pop("TEXCOORD_0")
        self.has("uv_channel_missing")
        self.assertTrue(self.result({"mesh":{"m":{"TEXCOORD_1":"paint"}}})["coverage_complete"])

    def test_multilayer_without_proof(self):
        self.obj["layers"]["extra"]=dict(self.obj["layers"]["paint"],active_render=False)
        self.has("uv_channel_not_verified")

    def test_nonindexed(self):
        del self.prim["indices"]
        self.assertTrue(self.result()["coverage_complete"])

    def test_invalid_index(self):
        self.data=self.data[:-2]+b"\x03\0"
        self.has("invalid_index")

    def test_bad_offset(self):
        self.g["accessors"][1]["byteOffset"]=4
        self.has("unsupported_accessor")

    def test_bad_stride(self):
        self.g["bufferViews"][1]["byteStride"]=4
        self.has("unsupported_accessor")

    def test_sparse(self):
        self.g["accessors"][1]["sparse"]={}
        self.has("unsupported_accessor")

    def test_winding_inverted(self):
        self.data=self.data[:-6]+np.array([2,1,0],dtype="<u2").tobytes()
        self.has("winding_mismatch")

    def test_non_skinned_different_space(self):
        del self.g["nodes"][0]["skin"]
        self.g["nodes"][0]["translation"]=[2,4,0]
        self.has("coordinate_space_mismatch")

    def test_wrong_topology(self):
        self.prim["mode"]=5
        self.has("unsupported_topology")

    def test_coincident_position_distinct_uv(self):
        self.data=self.data[:12]+self.data[:12]+self.data[24:]
        self.obj["world"][1]=self.obj["world"][0]
        self.assertTrue(self.result()["coverage_complete"])
        self.obj["layers"]["paint"]["coordinates"].reverse()
        self.has("triangle_mismatch")

    def test_two_candidates_ambiguous(self):
        a=np.array([[[0,0,0,0,0],[1,0,0,1,0],[0,1,0,0,1]]],dtype=float)
        d=np.concatenate((a,a+1e-8))
        r=matching(d,d)
        self.assertEqual((r["matched"],r["ambiguous_source_faces"]), (2,2))

    def test_duplicate_or_missing_triangle_not_bijective(self):
        a=np.array([[[0,0,0,0,0],[1,0,0,1,0],[0,1,0,0,1]]],dtype=float)
        self.assertEqual(matching(np.concatenate((a,a)),a)["matched"],1)

    def test_source_pose_diff(self):
        self.obj["world"][2][2]*=2
        self.has("triangle_mismatch")

    def add_second_channel(self, uv):
        self.obj["layers"]["aux"]=dict(active_render=False,coordinates=uv,
                                       triangle_loops=[[0,1,2]])
        self.data+=bytes(2)
        self.data+=(np.array(uv,dtype="<f4")*[1,-1]+[0,1]).astype("<f4").tobytes()
        self.g["buffers"][0]["byteLength"]=len(self.data)
        self.g["bufferViews"].append(dict(buffer=0,byteOffset=68,byteLength=24))
        self.g["accessors"].append(dict(bufferView=3,componentType=5126,count=3,type="VEC2"))
        self.prim["attributes"]["TEXCOORD_1"]=3
        self.discover=True

    def test_exact_discovery_distinct_maps(self):
        self.add_second_channel([[.5,1],[1,.5],[.5,0]])
        self.assertTrue(self.result()["coverage_complete"])
        self.assertIn("aux",[r.get("source_uv") for r in self.result()["rows"]])

    def test_identical_maps_are_ambiguous(self):
        self.add_second_channel(self.obj["layers"]["paint"]["coordinates"])
        self.has("uv_channel_not_verified")
