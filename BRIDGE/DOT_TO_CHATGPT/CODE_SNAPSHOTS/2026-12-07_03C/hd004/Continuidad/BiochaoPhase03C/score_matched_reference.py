"""Score matching-pose diagnostics and explicitly reject clipped/blank captures."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from prepare_matched_reference import load,sha

def measure(contract,reference):
    q=load(contract); receipt=load(reference.with_suffix(".json")); dx=Path(q["capture"])
    if (sha(contract)!=receipt["contract_sha256"] or sha(reference)!=receipt["image_sha256"]
            or sha(dx)!=q["capture_sha256"]): raise ValueError("unverified image inputs")
    with Image.open(dx) as d,Image.open(reference) as b:
        d=d.convert("RGB"); b=b.convert("RGBA")
    if list(d.size)!=q["resolution"] or b.size!=d.size:raise ValueError("viewport mismatch")
    da=np.asarray(d); ba=np.asarray(b)
    background=(19,23,31)
    dm=np.any(da!=background,axis=2); bm=ba[:,:,3]>127
    margin=2
    def guard(mask):
        return dict(pixels=int(mask.sum()),touches_edge=bool(mask[:margin].any() or mask[-margin:].any()
                    or mask[:,:margin].any() or mask[:,-margin:].any()))
    viewport={"dx11":guard(dm),"blender":guard(bm)}
    viewport_ok=all(not x["touches_edge"] and x["pixels"]>200 for x in viewport.values())
    def erode(mask):
        return np.asarray(Image.fromarray(mask.astype(np.uint8)*255).filter(ImageFilter.MinFilter(5)))>0
    inner=erode(dm)&erode(ba[:,:,3]==255)
    delta=np.abs(da.astype(np.int16)-ba[:,:,:3].astype(np.int16)).max(axis=2)
    result=dict(scope="Matched lab projection, neutral base color, bind/rest only; no visual approval.",
       dex=q["dex"], viewport=viewport, viewport_ok=viewport_ok,
       state="needs_human_review" if viewport_ok else "blocked_blank_or_clipped",
       silhouette_iou=float((dm&bm).sum()/max(1,(dm|bm).sum())),
       common_interior=int(inner.sum()),interior_within_2=float((delta[inner]<=2).mean()) if inner.any() else None,
       note="DX11 clear-color mask is approximate; exact clear-colored surfaces can be missed. Excludes Blender partial coverage and 2 px of silhouette edges. Color delta is diagnostic, not pass/fail.",
       visually_approved=False)
    card=Image.new("RGB",(2*d.width,d.height+26),background)
    label=ImageDraw.Draw(card)
    label.text((8,5),"DX11: Ruta B | "+result["state"],fill="white")
    label.text((d.width+8,5),"Blender original | base color | bind/rest",fill="white")
    card.paste(d,(0,26));card.paste(b,(d.width,26),b.getchannel("A"))
    return result,card
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("contract","reference","out"):p.add_argument(arg,type=Path)
    a=p.parse_args()
    if a.out.exists() or a.out.with_suffix(".png").exists():raise FileExistsError(a.out)
    result,card=measure(a.contract,a.reference)
    card.save(a.out.with_suffix(".png"))
    with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
