import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from matched_fitted_camera import sha, read

BG=np.array([19,23,31])

def bounds(mask):
    y,x=np.where(mask)
    if not len(x):
        return dict(pixels=0,bbox=None,normalized_margins=None,min_margin_pass=False)
    h,w=mask.shape
    m=[x.min()/w,y.min()/h,(w-1-x.max())/w,(h-1-y.max())/h]
    return dict(pixels=int(mask.sum()),bbox=list(map(int,(x.min(),y.min(),x.max(),y.max()))),
                normalized_margins=list(map(float,m)),min_margin_pass=bool(min(m)>=.03))

def score(receipt,reference=None):
    rows=[]
    for f in receipt.parent.glob("*-Camera.json"):
        q=read(f)
        d=Path(q["capture"])
        if sha(d)!=q["capture_sha256"]:
            raise ValueError("unverified capture")
        with Image.open(d) as im:
            dx=np.asarray(im.convert("RGB"))
        dm=np.any(dx!=BG,axis=2)
        r=dict(dex=q["dex"],label=q["label"],dx11=bounds(dm),dx11_sha256=sha(d),
               matrix=q["computed_matrix"],first_matrix_error=q["camera_first_matrix_max_error"])
        if reference:
            b=reference/(q["label"]+"-Blender.png")
            rec=read(b.with_suffix(".json"))
            if sha(f)!=rec["contract_sha256"] or sha(b)!=rec["image_sha256"]:
                raise ValueError("unverified Blender image")
            with Image.open(b) as im:
                bl=np.asarray(im.convert("RGBA"))
            bm=bl[:,:,3]>127
            def eroded(mask):
                return np.asarray(Image.fromarray(mask.astype(np.uint8)*255).filter(ImageFilter.MinFilter(5)))>0
            union=int((dm|bm).sum())
            inside=eroded(dm)&eroded(bl[:,:,3]==255)
            delta=np.max(np.abs(dx.astype(np.int16)-bl[:,:,:3].astype(np.int16)),axis=2)
            r.update(blender=bounds(bm),blender_sha256=sha(b),
                silhouette_iou=float((dm&bm).sum()/union) if union else None,
                common_interior=int(inside.sum()),
                interior_within_2=float((delta[inside]<=2).mean()) if inside.any() else None)
        rows.append(r)
    return dict(scope="clear-color mask (approximate), bind pose, neutral Base Color/alpha; no visual acceptance",
                views=sorted(rows,key=lambda a:a["label"]))

if __name__=="__main__":
    p=argparse.ArgumentParser(description="Score fitted DX11 and optional pinned Blender images.")
    p.add_argument("fit_receipt",type=Path)
    p.add_argument("--blender",type=Path)
    a=p.parse_args()
    print(json.dumps(score(a.fit_receipt,a.blender),indent=2))
