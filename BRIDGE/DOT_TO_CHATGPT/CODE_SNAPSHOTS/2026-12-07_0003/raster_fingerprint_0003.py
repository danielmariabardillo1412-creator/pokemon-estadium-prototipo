"""Independent coverage rasterization of Blender source triangles.

This diagnostic matches point sample locations, not color or shading.
D3D 4x standard positions are hypotheses until compared with actual bytes.
"""
import numpy as np
from metrics_0003 import *

PATTERN=((6,2),(14,6),(2,10),(10,14)) # sixteenths from upper-left

def raster(points, triangles, offsets=PATTERN, fixed=True):
    w,h=SIZE
    hit=np.zeros((h,w,len(offsets)),dtype=bool)
    scale=256 if fixed else 1
    xy=np.rint(points*scale).astype(np.int64) if fixed else points
    for inds in triangles:
        p=xy[inds]
        dx,dy=(p[1]-p[0]); ex,ey=(p[2]-p[0])
        area=dx*ey-dy*ex
        if area==0:continue
        if area<0:p=p[[0,2,1]]
        l,t=np.floor(p.min(axis=0)/scale).astype(int);r,b=np.ceil(p.max(axis=0)/scale).astype(int)
        l,t,r,b=max(l,0),max(t,0),min(r,w),min(b,h)
        if l>=r or t>=b:continue
        xs=np.arange(l,r,dtype=np.int64)[None,:]*scale
        ys=np.arange(t,b,dtype=np.int64)[:,None]*scale
        for i,(ox,oy) in enumerate(offsets):
            x=xs+ox*(scale/16);y=ys+oy*(scale/16)
            m=True
            for j in range(3):
                ax,ay=p[j];dx,dy=p[(j+1)%3]-p[j]
                q=dx*(y-ay)-dy*(x-ax)
                top_left=(dy<0 or (dy==0 and dx>0))
                m=m & ((q>0)|((q==0)&top_left))
            hit[t:b,l:r,i]|=m
    return np.rint(hit.mean(axis=2)*255).astype(np.uint8)

def run2(dex,bundle=WORK):
    witness=(OLD/"098.json") if dex==98 else DATA/f"Phase03C/ChannelDiagnosis/{dex:03}.json"
    doc=read(witness)
    fit=read(OLD/NAMES[dex]/"FitDrawEvidence.json")
    if doc["source_sha"]!=fit["source_sha256"]:raise ValueError("unverified source")
    points,triangles=[],[]
    for entry in doc["objects"].values():
        o=entry["original"]
        triangles.extend(np.asarray(o["triangles"])+len(points))
        points.extend(o["world"])
    p=np.c_[points,np.ones(len(points))]
    triangles=np.asarray(triangles,dtype=int)
    if triangles.min()<0 or triangles.max()>=len(p):raise ValueError("invalid source triangle")
    geo=bundle/f"{dex:03}-geometry"; ref=bundle/f"{dex:03}-Blender-geometry"
    rec=read(geo/"Receipt.json"); stats=read(bundle/f"{dex:03}-Metrics.json")
    lut=np.asarray(read(bundle/"Swatches.json")["msaa_alpha"],dtype=np.uint8)
    if len(lut)!=5 or lut[0]!=0 or lut[-1]!=255:raise ValueError("invalid device resolve lookup")
    output=[]
    for d,sc in zip(rec["views"],stats["views"],strict=True):
        label=d["label"]
        if sc["label"]!=label or sc["camera"]["behind_clip"]:raise ValueError("unsupported clipping")
        if any(q["state"]["cull"]!="1" or q["state"]["a2c"]!="0" for q in d["draws"]):
            raise ValueError("raster fingerprint supports uncullled, opaque coverage only")
        b=read(ref/f"{label}.json")
        da=get(geo/f"{label}.png",d["png_sha256"])[:,:,3]
        ba=get(ref/f"{label}.png",b["image_sha256"])[:,:,3]
        # Independent authoritative Blender camera, not the DX camera.
        xy=pixel(p@np.asarray(sc["camera"]["blender_view_projection"]))
        pre=raster(xy,triangles); dx_fixed=lut[np.rint(pre.astype(float)*4/255).astype(int)]; center=raster(xy,triangles,((8,8),))
        output.append(dict(label=label,yaw=d["yaw"], triangles=len(triangles),
            hypothesis="D3D11 standard 4x positions, 1/256 fixed-point snap, top-left fill and independently measured resolve bytes; Blender original triangle vertices and measured Blender camera",
            matched_sampling=masks(da,dx_fixed),center_sampling=masks(da,center),
            cycles_vs_center=masks(ba,center),cycles_vs_matched_sampling=masks(ba,dx_fixed),
            alpha_exact_error=int(np.sum(da!=dx_fixed)),
            alpha_hist_dx11={int(c):int(n) for c,n in zip(*np.unique(da,return_counts=True))},
            alpha_hist_matched={int(c):int(n) for c,n in zip(*np.unique(dx_fixed,return_counts=True))}))
    (bundle/f"{dex:03}-Raster.json").write_text(json.dumps(output,indent=2)+"\n")
    for x in output:print(dex,x["yaw"],x["matched_sampling"]["strict_iou"],x["center_sampling"]["strict_iou"],x["alpha_exact_error"],flush=True)

if __name__=="__main__":run2(int(sys.argv[1]))
