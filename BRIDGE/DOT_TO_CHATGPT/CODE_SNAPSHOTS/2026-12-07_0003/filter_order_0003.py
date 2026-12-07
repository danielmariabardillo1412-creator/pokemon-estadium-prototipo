"""Compare texture sampling before and after transfer on observed Blender UVs."""
from trace_uv_010_0003 import *

def bilinear(tex,uv):
    h,w=tex.shape[:2]; f=np.array(uv)*[w,h]-.5
    i,j=np.floor(f).astype(int); s,t=f-[i,j]
    return (tex[j%h,i%w]*(1-s)*(1-t)+tex[j%h,(i+1)%w]*s*(1-t)+
            tex[(j+1)%h,i%w]*(1-s)*t+tex[(j+1)%h,(i+1)%w]*s*t)

def run():
    doc=read(WORK/"010-UVReadback.json")
    pins=read(WORK/"010-UVLandmarks.json")
    atlas=DATA/"Phase03/Models/010/f6d4da131d92f7be"/(pins["atlas_sha256"]+".png")
    if sha(atlas)!=pins["atlas_sha256"]:raise ValueError("atlas")
    with Image.open(atlas) as im:encoded=np.array(im.convert("RGB"))/255.
    decoded=decode_srgb(encoded)
    errors=[[],[]];n=0
    for f in doc:
        for s in f["samples"]:
            u,v,_,a=s["blender_shader_uv_alpha"]
            u1,v1=s["center_ray"][0]["sample_uv"]
            disagreement=np.linalg.norm(np.array([u,1-v])-np.array([u1,v1]))
            uv=[u,1-v];s["point_uv_disagreement"]=float(disagreement)
            sr=np.rint(255*bilinear(encoded,uv)).astype(int)
            li=np.rint(255*encode_srgb(bilinear(decoded,uv))).astype(int)
            s["interpolate_encoded"]=sr.tolist();s["decode_then_interpolate"]=li.tolist()
            err=[int(np.max(np.abs(x-s["blender"]))) for x in (sr,li)]
            s["max_error_against_blender"]=err
            if a>.999 and disagreement<.0002:
                for i,e in enumerate(err):errors[i].append(e)
    q=dict(observed_uv_subset=dict(count=len(errors[0]),encoded_mae=float(np.mean(errors[0])),linear_mae=float(np.mean(errors[1])),
          encoded_max=max(errors[0]),linear_max=max(errors[1]),encoded_within_2=sum(x<=2 for x in errors[0]),linear_within_2=sum(x<=2 for x in errors[1])),
          uv_readback_sha256=sha(WORK/"010-UVReadback.json"),views=doc)
    (WORK/"010-FilterOrder.json").write_text(json.dumps(q,indent=2)+"\n")
    print(q["observed_uv_subset"])
if __name__=="__main__":run()
