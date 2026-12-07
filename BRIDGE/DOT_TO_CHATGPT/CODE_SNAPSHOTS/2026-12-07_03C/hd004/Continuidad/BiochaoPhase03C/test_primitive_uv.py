import hashlib,json,struct,tempfile,unittest
from pathlib import Path
from uv_witness import verify_primitive_uv0

class PrimitiveWitness(unittest.TestCase):
    def make(self,p,mismatch=False):
        xyz=[(0.,0.,0.),(1.,0.,0.),(0.,1.,0.)]
        uv=[(0.,0.),(1.,0.),(0.,1.)]
        rows=sorted((*a,*b) for a,b in zip(xyz,uv,strict=True))
        sha=hashlib.sha256(json.dumps([rows]).encode()).hexdigest()
        if mismatch: uv[1],uv[2]=uv[2],uv[1]
        glb=dict(nodes=[dict(mesh=0,name="o")],meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,TEXCOORD_0=1),material=0)])],materials=[dict(name="material")],
          accessors=[dict(componentType=5126,count=3,type=shape,bufferView=i) for i,shape in enumerate(("VEC3","VEC2"))],
          bufferViews=[dict(byteLength=36,byteOffset=0),dict(byteLength=24,byteOffset=36)])
        data=json.dumps(glb).encode()
        data+=b" "*((-len(data))%4)
        buf=struct.pack("<15f",*(v for a in xyz+uv for v in a))
        p.write_bytes(struct.pack("<4sIIII",b"glTF",2,28+len(buf)+len(data),len(data),0x4e4f534a)+data+
               struct.pack("<II",len(buf),0x004e4942)+buf)
        return dict(objects=[dict(object="o",primitive_witness=dict(active_layer="UV2",materials={"material":dict(count=1,sha=sha)}))])
    def test_exact_and_swapped_corners(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"carrier.glb"
            self.assertTrue(verify_primitive_uv0(p,self.make(p)))
            self.assertFalse(verify_primitive_uv0(p,self.make(p,True)))

if __name__=="__main__":unittest.main()
