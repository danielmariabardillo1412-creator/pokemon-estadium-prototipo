"""Pinpoint Caterpie residuals: source triangles, point UVs and original atlas samples."""
from metrics_0003 import *

def decode_srgb(x):
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def encode_srgb(x):
    return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def tex_sample(tex,uv):
    h,w=tex.shape[:2]; f=np.array(uv)*[w,h]-.5
    i,j=np.floor(f).astype(int); s,t=f-[i,j]
    rgb=(tex[j%h,i%w]*(1-s)*(1-t)+tex[j%h,(i+1)%w]*s*(1-t)+
         tex[(j+1)%h,i%w]*(1-s)*t+tex[(j+1)%h,(i+1)%w]*s*t)
    return np.rint(encode_srgb(rgb)*255).astype(int).tolist()

def main():
    dex=10; metric=read(WORK/"010-Metrics.json"); ids=read(WORK/"010-VisibleID.json")
    witness=read(DATA/"Phase03C/ChannelDiagnosis/010.json")
    obj=next(iter(witness["objects"].values()))["original"]
    p=np.c_[obj["world"],np.ones(len(obj["world"]))]
    tri=np.asarray(obj["triangles"]);mats=np.asarray(obj["materials"])
    layer=obj["layers"]["Attribute"]; uv=np.asarray(layer["coordinates"])[np.asarray(layer["triangle_loops"])]
    old=OLD/NAMES[dex]; bindings=read(old/"TextureBindings.json")
    images={k["textures"][0]["sha256"] for k in bindings}
    if len(images)!=1:raise ValueError("atlas")
    srcdir=DATA/"Phase03/Models/010/f6d4da131d92f7be"
    atlas=srcdir/(images.pop()+".png")
    if sha(atlas)!=atlas.stem:raise ValueError("atlas pin")
    with Image.open(atlas) as im:tex=decode_srgb(np.array(im.convert("RGB"))/255.)
    frames=[]
    for q,iv in zip(metric["views"],ids,strict=True):
        proj=np.asarray(q["camera"]["blender_view_projection"]); coords=p@proj
        screen=pixel(coords)[tri]; depth=(coords[:,2]/coords[:,3])[tri]; clipw=coords[:,3][tri]
        v0=screen[:,0];ab=screen[:,1]-v0;ac=screen[:,2]-v0
        det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
        rows=[]
        for pr in iv["per_material"]:
            for pt in pr["worst"]:
                target=np.array([pt["x"]+.5,pt["y"]+.5]); tp=target-v0
                t=(tp[:,0]*ac[:,1]-tp[:,1]*ac[:,0])/np.where(det==0,np.nan,det)
                u=(ab[:,0]*tp[:,1]-ab[:,1]*tp[:,0])/np.where(det==0,np.nan,det)
                b=np.c_[1-t-u,t,u]
                near=np.flatnonzero(np.min(b,axis=1)>=-1e-8)
                z=(b[near]*depth[near]).sum(axis=1)
                k=near[np.argsort(z)[:3]]
                samples=[]
                for idx in k:
                    beta=b[idx]/clipw[idx];beta/=beta.sum()
                    a=beta@uv[idx]
                    f=[1-abs((2*a[0])%2-1),1-a[1]]
                    samples.append(dict(triangle=int(idx),material=str(mats[idx]),depth=float((b[idx]*depth[idx]).sum()),
                        raw_uv=a.tolist(),sample_uv=f,rgb=tex_sample(tex,f),barycentric=beta.tolist()))
                rows.append(dict(pt,material=pr["material"],center_ray=samples))
        frames.append(dict(label=q["label"],samples=rows))
    (WORK/"010-UVLandmarks.json").write_text(json.dumps(dict(atlas_sha256=sha(atlas),views=frames),indent=2)+"\n")
    for f in frames:
        print(f["label"],[(z["material"],z["dx"],z["blender"],[s["rgb"] for s in z["center_ray"][:2]]) for z in f["samples"][:5]])

if __name__=="__main__":main()
