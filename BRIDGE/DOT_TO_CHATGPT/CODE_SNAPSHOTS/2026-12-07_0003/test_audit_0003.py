import copy, tempfile, unittest
from pathlib import Path
import numpy as np
from PIL import Image
from run_audit_0003 import ANGLES, expected, strict_rows, parse_camera
from metrics_0003 import compare_camera, masks, erode, rgb_delta, get
from instrument_0003 import one,sha

class DrawTests(unittest.TestCase):
    def setUp(self):
        self.doc={"scenes":[{"nodes":[0,1,2]}],"nodes":[{"mesh":0,"name":n} for n in ("one","two","hidden")],
          "meshes":[{"primitives":[{"indices":0,"attributes":{"POSITION":1},"material":0},
              {"indices":0,"attributes":{"POSITION":1},"material":0}]}],
          "accessors":[{"count":3},{"count":3}],"materials":[{"name":"a"}]}
        self.ex,self.skip=expected(self.doc,dict(one=True,two=True,hidden=False),dict(a=3))
        self.rows=list(self.ex.values())
    def over(self,changes):
        rows=copy.deepcopy(self.rows);rows[0].update(changes)
        with self.assertRaises(ValueError):strict_rows(self.ex,rows)
    def test_exact(self):self.assertEqual(len(strict_rows(self.ex,self.rows)),4)
    def test_hidden(self):
        self.assertEqual(len(self.skip),2)
        self.assertEqual({q["node"] for q in self.skip},{2})
    def test_missing(self):
        with self.assertRaisesRegex(ValueError,"missing"):strict_rows(self.ex,self.rows[1:])
    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):strict_rows(self.ex,self.rows+self.rows[:1])
    def test_wrong_material(self):self.over(dict(material=2))
    def test_zero_program(self):self.over(dict(program=0))
    def test_wrong_program(self):self.over(dict(program=4))
    def test_wrong_count(self):self.over(dict(count=6))
    def test_wrong_call_type(self):self.over(dict(indexed=0))
    def test_wrong_node(self):self.over(dict(node=2))
    def test_wrong_primitive(self):self.over(dict(primitive=7))
    def test_missing_instance(self):
        with self.assertRaisesRegex(ValueError,"missing"):strict_rows(self.ex,[r for r in self.rows if r["node"]==0])
    def test_no_visibility_guess(self):
        with self.assertRaisesRegex(ValueError,"visibility"):expected(self.doc,dict(one=True,two=True),dict(a=3))

class CameraTests(unittest.TestCase):
    def make_rows(self):
        return [f"[qa-frame] label={i}_0 tick={i+1} dex=10 requested={y} applied={y} role=0 fraction=0 stamp=123 "+" ".join(["0"]*48) for i,y in enumerate(ANGLES)]
    def test_four(self):self.assertEqual(len(parse_camera("\n".join(self.make_rows()))),4)
    def test_absent(self):
        with self.assertRaises(ValueError):parse_camera("\n".join(self.make_rows()[:-1]))
    def test_duplicate(self):
        with self.assertRaises(ValueError):parse_camera("\n".join(self.make_rows()+self.make_rows()[:1]))
    def test_no_historical_guess(self):
        with self.assertRaises(ValueError):parse_camera("[fid003-native] matrix= 42")
    def fixture(self):
        m=np.eye(4); m[3,0]=.1234
        dx=dict(label="0_0",yaw=0,tick=1,camera=dict(model=list(m.flat),view=list(np.eye(4).flat),projection=list(np.eye(4).flat)),
          draws=[dict(binding=dict(shader_matrix=list(m.flat)))])
        from metrics_0003 import AXES
        bc=dict(camera=dict(label="0_0",yaw=0,tick=1,resolution=[900,650],pixel_aspect=[1,1],
           projection=np.eye(4).tolist(),view=(AXES@m).T.tolist()))
        return dx,bc,dict(renderer_units=1.,model_scale=1.,renderer_origin=[0,0,0]),np.array([[.2,.3,.1]])
    def test_basis_transform(self):self.assertTrue(compare_camera(*self.fixture())["pass"])
    def test_transposed_bound(self):
        d,b,f,p=self.fixture();d["draws"][0]["binding"]["shader_matrix"]=list(np.array(d["camera"]["model"]).reshape(4,4).T.flat)
        self.assertFalse(compare_camera(d,b,f,p)["pass"])
    def test_aspect(self):
        d,b,f,p=self.fixture();b["camera"]["projection"][0][0]=1.01
        self.assertFalse(compare_camera(d,b,f,p)["pass"])
    def test_depth_projection(self):
        d,b,f,p=self.fixture();b["camera"]["projection"][2][2]=.99
        self.assertFalse(compare_camera(d,b,f,p)["pass"])
    def test_tick_not_match(self):
        d,b,f,p=self.fixture();b["camera"]["tick"]=2
        with self.assertRaises(ValueError):compare_camera(d,b,f,p)
    def test_yaw_not_match(self):
        d,b,f,p=self.fixture();b["camera"]["yaw"]=180
        with self.assertRaises(ValueError):compare_camera(d,b,f,p)
    def test_screen_gate(self):
        d,b,f,p=self.fixture();b["camera"]["view"][0][3]+=.002
        self.assertGreater(compare_camera(d,b,f,p)["max_pixels"],.5)
        self.assertFalse(compare_camera(d,b,f,p)["pass"])

class ImageTests(unittest.TestCase):
    def test_background_rgb_not_used(self):
        img=np.empty((10,10,4),dtype=np.uint8);img[:,:,:3]=[19,23,31];img[:,:,3]=0;img[1,2,3]=255
        q=masks(img[:,:,3],img[:,:,3]);self.assertEqual(q["dx11"]["pixels"],1)
    def test_resolved_background_rgb_not_used(self):
        img=np.zeros((10,10,4),dtype=np.uint8);img[:,:,:3]=123;img[4,4,3]=255
        self.assertEqual(masks(img[:,:,3],img[:,:,3])["dx11"]["pixels"],1)
    def test_partial_alpha_not_opaque(self):
        a=np.array([[0,64,127,191,255]],dtype=np.uint8)
        self.assertEqual(masks(a,a)["dx11"]["pixels"],2)
    def test_erosion(self):
        a=np.zeros((11,11),bool);a[1:10,1:10]=1
        self.assertEqual(int(erode(a,2).sum()),25)
    def test_strict_is_not_tolerant(self):
        a=np.zeros((12,12),np.uint8);a[2:7,2:7]=255;b=np.roll(a,1,axis=1)
        m=masks(a,b);self.assertLess(m["strict_iou"],1);self.assertEqual(m["secondary_edge_1px_iou"],1)
    def test_empty(self):
        a=np.zeros((2,2),np.uint8)
        with self.assertRaises(ValueError):masks(a,a)
    def test_dimensions(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.png";Image.new("RGBA",(1,2)).save(p)
            with self.assertRaisesRegex(ValueError,"contract"):get(p,sha(p))
    def test_hash_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.png";Image.new("RGBA",(900,650)).save(p);h=sha(p);p.write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError,"digest"):get(p,h)
    def test_truncated(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.png";Image.new("RGBA",(900,650)).save(p);p.write_bytes(p.read_bytes()[:50])
            with self.assertRaises(OSError):get(p,sha(p))
    def test_readonly_median(self):
        a=np.zeros((2,2,4),np.uint8);b=a.copy();b[1,1,0]=10
        x,y=a.tobytes(),b.tobytes()
        self.assertEqual(rgb_delta(a,b,np.ones((2,2),bool))["within_2"],.75)
        self.assertEqual((a.tobytes(),b.tobytes()),(x,y))
    def test_source_anchor_ambiguity(self):
        with self.assertRaises(ValueError):one("before before","before","after")

if __name__=="__main__":unittest.main()
