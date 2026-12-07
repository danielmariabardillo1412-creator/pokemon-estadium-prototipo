import tempfile,unittest,dataclasses
from pathlib import Path
import numpy as np
from verify_fixture_0004 import coverage,read4,DT,sha
from color_profile_0004 import Profile,select,image_metadata
from verify_texture_0004 import format_ref

class Samples(unittest.TestCase):
    def setUp(self):
        self.pos=np.array([[-.125,-.375],[.375,-.125],[-.375,.125],[.125,.375]])
    def test_four_indices_distinct(self):
        x=coverage(self.pos)
        self.assertEqual(x.shape,(64,4)); self.assertEqual(np.unique(x,axis=1).shape,(64,4))
    def test_no_single_center_alias(self):
        self.assertGreater((coverage(self.pos)!=coverage(np.zeros((1,2)))).sum(),0)
    def test_axis_swap_detectable(self):
        self.assertFalse(np.array_equal(coverage(self.pos),coverage(self.pos[:,::-1])))
    def test_motion_detectable(self):
        self.assertFalse(np.array_equal(coverage(self.pos),coverage(self.pos+.07)))
    def test_exact_record_format(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"r"; np.zeros((3,7,4),dtype=DT).tofile(p)
            self.assertEqual(read4(p,7,3).shape,(3,7,4))
    def test_truncated(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"r"; p.write_bytes(bytes(63))
            with self.assertRaises(ValueError):read4(p,1,1)
    def test_bad_dimensions(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"r"; p.write_bytes(bytes(64))
            with self.assertRaises(ValueError):read4(p,1,2)
    def test_pixel_hash_changes(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"r";p.write_bytes(bytes(64));h=sha(p);p.write_bytes(bytes([1])+bytes(63))
            self.assertNotEqual(sha(p),h)

class Profiles(unittest.TestCase):
    def p(self):
        return Profile("SRGB","ENCODED","AFTER_FILTER","LINEAR","REPEAT","CLAMP","MIP_0","OPAQUE","synthetic")
    def test_encoded(self): self.assertEqual(select(self.p()),(28,"SRGB_AFTER"))
    def test_srgb_hardware(self):
        self.assertEqual(select(dataclasses.replace(self.p(),filter_domain="LINEAR",decode_stage="BEFORE_FILTER")),(29,"NONE"))
    def test_linear(self):
        self.assertEqual(select(dataclasses.replace(self.p(),encoding="LINEAR",filter_domain="LINEAR",decode_stage="NONE")),(28,"NONE"))
    def test_missing_transfer(self):
        with self.assertRaises(ValueError):select(dataclasses.replace(self.p(),decode_stage="NONE"))
    def test_unknown(self):
        with self.assertRaises(ValueError):select(dataclasses.replace(self.p(),filter_domain="UNKNOWN"))
    def test_contradiction(self):
        with self.assertRaises(ValueError):select(dataclasses.replace(self.p(),encoding="LINEAR"))
    def test_alpha_mode_unverified(self):
        with self.assertRaises(ValueError):select(dataclasses.replace(self.p(),alpha="PREMULTIPLIED"))
    def test_name_dex_hash_not_in_policy(self):
        a=dict(color_space="sRGB",interpolation="Linear",extension="EXTEND")
        self.assertEqual(image_metadata(dict(a,name="a",dex=1,hash="h")),image_metadata(dict(a,name="b",dex=151,hash="p")))
    def test_alpha_no_decode(self):
        a=np.array([[0,.2,.3,.4],[1,.5,.9,.8]])
        x=[format_ref(a,[(0,1)],i)[0] for i in range(3)]
        self.assertTrue(all(abs(p[3]-.6)<1e-12 for p in x))
        self.assertGreater(abs(x[0][0]-x[1][0]),.25)
    def test_wrap_metadata(self):
        q=image_metadata(dict(color_space="sRGB",interpolation="Linear",extension="REPEAT"))
        self.assertEqual((q["wrap_u"],q["wrap_v"]),("REPEAT","REPEAT"))
        with self.assertRaises(ValueError):select(Profile(**q))
    def test_explicit_mip_only(self):
        with self.assertRaises(ValueError):select(dataclasses.replace(self.p(),lod="AUTO"))
if __name__=="__main__":unittest.main()
