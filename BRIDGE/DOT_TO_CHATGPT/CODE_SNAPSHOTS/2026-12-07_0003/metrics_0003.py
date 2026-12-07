"""Separate geometric coverage, shader alpha and neutral Base Color."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from instrument_0003 import *

# Blender world (x,y,z) -> glTF world (x,z,-y), for row vectors.
AXES=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],dtype=float)
SIZE=(900,650)

def pixel(clip):
    if np.any(clip[:,3]<=0):raise ValueError("point behind camera")
    return (clip[:,:2]/clip[:,3,None]*[.5,-.5]+.5)*SIZE

def compare_camera(d,b,fit,points):
    q=d["camera"]; bc=b["camera"]
    if (bc["label"],bc["yaw"],bc["tick"],bc["resolution"],bc["pixel_aspect"])!=(d["label"],d["yaw"],d["tick"],list(SIZE),[1,1]):
        raise ValueError("reference camera identity")
    observed=np.array(d["draws"][0]["binding"]["shader_matrix"]).reshape(4,4)
    factored=np.array(q["model"]).reshape(4,4)@np.array(q["view"]).reshape(4,4)@np.array(q["projection"]).reshape(4,4)
    hosterr=float(np.max(np.abs(factored-observed)))
    scale=fit["renderer_units"]; total=scale*fit["model_scale"]
    norm=np.diag([scale,scale,scale,1.]);norm[3,:3]=-scale*np.array(fit["renderer_origin"])
    gpu=AXES@norm@observed/total
    ref=(np.array(bc["projection"])@np.array(bc["view"])).T
    # Compare pre-VS-z-remap GL clip projections; shader changes z to .5*(z+w), not xy.
    p=np.c_[points,np.ones(len(points))]
    gd=p@gpu; bd=p@ref
    a,e=pixel(gd),pixel(bd)
    error=np.linalg.norm(a-e,axis=1)
    clip=np.abs(gd[:,:3])<=gd[:,3,None]
    idx=np.argsort(error)[-3:][::-1]
    numeric=dict(bound_vs_factored=hosterr,normalized_matrix_max=float(np.max(np.abs(gpu-ref))),
        normalized_gpu=gpu.tolist(),blender_view_projection=ref.tolist(),point_count=len(points),
        max_pixels=float(error.max()),behind_clip=int(np.sum(~np.all(clip,axis=1))),
        worst=[dict(index=int(i),dx11=a[i].tolist(),blender=e[i].tolist(),distance=float(error[i])) for i in idx])
    numeric["pass"]=hosterr<=.004 and numeric["normalized_matrix_max"]<=.004 and numeric["max_pixels"]<=.5
    return numeric

def dilate(mask):return np.array(Image.fromarray(mask.astype(np.uint8)).filter(ImageFilter.MaxFilter(3)))>0
def erode(mask,n):return np.array(Image.fromarray(mask.astype(np.uint8)).filter(ImageFilter.MinFilter(2*n+1)))>0

def info(m):
    y,x=m.nonzero()
    if not len(x):raise ValueError("empty mask")
    h,w=m.shape
    return dict(pixels=len(x),bbox=list(map(int,(x.min(),y.min(),x.max(),y.max()))),
        margins=list(map(float,(x.min()/w,y.min()/h,(w-1-x.max())/w,(h-1-y.max())/h))))

def masks(a,b):
    if a.shape!=b.shape or a.dtype!=np.uint8 or b.dtype!=np.uint8:raise ValueError("mask contract")
    x=a>127;y=b>127; union=int((x|y).sum()); inter=int((x&y).sum())
    if not inter:raise ValueError("blank/no overlap mask")
    extra=x&~y;missing=y&~x;tolerated=(extra&dilate(y))|(missing&dilate(x))
    return dict(dx11=info(x),blender=info(y),strict_iou=inter/union,
        secondary_edge_1px_iou=(inter+int(tolerated.sum()))/union,
        dx11_only=int(extra.sum()),blender_only=int(missing.sum()),
        edge_1px_differences=int(tolerated.sum()),outside_1px=int((extra|missing).sum()-tolerated.sum()))

def rgb_delta(a,b,region):
    q=np.abs(a[:,:,:3].astype(np.int16)-b[:,:,:3].astype(np.int16))[region]
    if not len(q):raise ValueError("empty color comparison")
    maxc=q.max(axis=1)
    return dict(pixels=len(q),within_2=float(np.mean(maxc<=2)),mae=q.mean(axis=0).tolist(),
        max=q.max(axis=0).tolist(),percentiles=dict(zip(("50","90","95","99"),np.percentile(maxc,[50,90,95,99]).tolist())))

def get(p,digest):
    if sha(p)!=digest:raise ValueError("capture digest mismatch")
    with Image.open(p) as im:
        if im.mode!="RGBA" or im.size!=SIZE:raise ValueError("invalid RGBA contract")
        return np.array(im)

def run(dex,bundle=WORK):
    source_dir=DATA/"Phase03C/ChannelDiagnosis"
    witness=(OLD/"098.json") if dex==98 else source_dir/f"{dex:03}.json"
    doc=read(witness)
    fit=read(OLD/NAMES[dex]/"FitDrawEvidence.json")
    if doc["source_sha"]!=fit["source_sha256"]:raise ValueError("witness pin")
    points=np.array([p for entry in doc["objects"].values() for p in entry["original"]["world"]])
    cov=bundle/f"{dex:03}-coverage"; geo=bundle/f"{dex:03}-geometry"
    ref=bundle/f"{dex:03}-Blender-geometry"; col=bundle/f"{dex:03}-Blender-coverage"
    rc,rg=read(cov/"Receipt.json"), read(geo/"Receipt.json")
    tile=Image.new("RGB",(1350,848),(25,28,32)); pen=ImageDraw.Draw(tile)
    raster=bundle/f"{dex:03}-Raster.json"
    matched={x["label"]:x for x in read(raster)} if raster.exists() else {}
    results=[]
    for i,(dg,dc) in enumerate(zip(rg["views"],rc["views"],strict=True)):
        label=dg["label"]
        if dg["tick"]!=dc["tick"] or dg["label"]!=dc["label"]:raise ValueError("pass disagrees on capture identity")
        a=read(ref/f"{label}.json")
        da=get(geo/f"{label}.png",dg["png_sha256"]);ba=get(ref/f"{label}.png",a["image_sha256"])
        cb=compare_camera(dg,a,fit["fit"],points)
        geometry=masks(da[:,:,3],ba[:,:,3])
        geometric=np.minimum(da[:,:,3],ba[:,:,3])>127
        out=dict(label=label,yaw=dg["yaw"],camera=cb,blender_camera=a["camera"],geometry=geometry,
                 capture_hashes=dict(dx11_geometry=dg["png_sha256"],blender_geometry=a["image_sha256"],
                  dx11_coverage=dc["png_sha256"]))
        pass_geom=cb["pass"] and geometry["strict_iou"]>=.995 and min(geometry["dx11"]["margins"]+geometry["blender"]["margins"])>=.03
        aligned=matched.get(label,{}).get("matched_sampling",{})
        out["geometry_gate"]=pass_geom
        out["same_sampling_gate"]=bool(cb["pass"] and aligned.get("strict_iou",0)>=.995 and min(geometry["dx11"]["margins"]+geometry["blender"]["margins"])>=.03)
        alpha_dx=get(cov/f"{label}.png",dc["png_sha256"])
        out["dx11_alpha_vs_flat"]=dict(binary=masks(da[:,:,3],alpha_dx[:,:,3]),
            exact_pixel_mismatches=int(np.sum(da[:,:,3]!=alpha_dx[:,:,3])))
        if (col/f"{label}.json").exists():
            bb=read(col/f"{label}.json")
            alpha_b=get(col/f"{label}.png",bb["image_sha256"])
            out["capture_hashes"]["blender_coverage"]=bb["image_sha256"]
            out["coverage"]=masks(alpha_dx[:,:,3],alpha_b[:,:,3])
            out["coverage"]["difference_on_geometry_interior"]=int(np.sum((alpha_dx[:,:,3]!=alpha_b[:,:,3])&erode(geometric,2)))
            if out["same_sampling_gate"]:
                opaque=(alpha_dx[:,:,3]==255)&(alpha_b[:,:,3]==255)
                inner=erode(geometric,2)&erode(opaque,2)
                out["color"]=dict(uneroded=rgb_delta(alpha_dx,alpha_b,geometric&opaque),
                    radius_2=rgb_delta(alpha_dx,alpha_b,inner),
                    excluded=int((geometric&opaque).sum()-inner.sum()))
            else:out["color_status"]="blocked by geometry/camera gate"
        x=da[:,:,3]>127;y=ba[:,:,3]>127
        diff=np.zeros((SIZE[1],SIZE[0],3),dtype=np.uint8)
        diff[x&y]=(130,130,130);diff[x&~y]=(55,170,255);diff[y&~x]=(255,100,75)
        dx_masks=Image.fromarray(da[:,:,3]);bl_masks=Image.fromarray(ba[:,:,3])
        pen.text((6,i*212+3),f"{dex:03} {dg['yaw']} degrees | Blender mask | DX11 mask | Overlay | DX11 base/alpha | Strict IoU {geometry['strict_iou']:.7f}",fill="white")
        for j,im in enumerate((Image.fromarray(ba),Image.fromarray(da),bl_masks,dx_masks,Image.fromarray(diff),Image.fromarray(alpha_dx))):
            tile.paste(im.convert("RGB").resize((225,160)),(j*225,i*212+28))
        results.append(out)
    tile.save(bundle/f"{dex:03}-LOCAL-Contact.png")
    (bundle/f"{dex:03}-Metrics.json").write_text(json.dumps(dict(dex=dex,views=results,
        mask_threshold="alpha > 127; strict unchanged; edge 1px secondary",
        geometry_coverage="DXGI RGBA8 MSAA4 hardware resolve vs Cycles CPU 6 samples stochastic AA"),indent=2)+"\n")
    for x in results:print(dex,x["yaw"],x["camera"]["max_pixels"],x["geometry"]["strict_iou"],x["geometry"]["outside_1px"])

if __name__=="__main__":run(int(sys.argv[1]))
