"""Produce a visual-only framing transform from pinned source bind-world bounds.

No changes to geometry or renderer. A future host can apply model scale and
translation before existing view/projection, equally to A/B; Blender uses the
same fitted camera in source units. CPU containment is not a GPU receipt.
"""
import argparse,json,math,re
from pathlib import Path
from prepare_matched_reference import load,sha,dot

def fit(asset,witness,diagnosis):
    a=load(asset); w=load(witness); path=Path(w["receipt"]).resolve(); r=load(path)
    d=load(diagnosis); dex=int(a["dex"])
    if w["status"]!="candidate_dx11" or int(r["dex"])!=dex or r["clip_indices"]:
        raise ValueError("fixed single-species bind pose required")
    if a["source_sha256"]!=d["source_sha"] or sha(Path(a["source"]))!=d["source_sha"]:
        raise ValueError("source hash mismatch")
    if sha(Path(a["glb_path"]))!=r["geometry_sha"]:raise ValueError("carrier hash mismatch")
    v={m["object"] for m in a["meshes"] if not m["visibility"][0]}
    if not v or not v.issubset(d["objects"]):raise ValueError("source object mapping incomplete")
    points=[(x,z,-y) for n in v for x,y,z in d["objects"][n]["original"]["world"]]
    if not points or not all(math.isfinite(x) for p in points for x in p):raise ValueError("invalid source points")
    axes=list(zip(*points)); center=[(min(q)+max(q))/2 for q in axes]
    radius=max(math.dist(p,center) for p in points)
    if radius<=0:raise ValueError("degenerate bounds")
    log=(path.parent/"B/scene.log").read_text()
    m=re.findall(r"stock_origin=([^ ]+) stock_scale=([^ ]+) matrix=(.+)$",log,re.M)
    if len(m)!=1:raise ValueError("unverified renderer normalization")
    origin=[float(x) for x in m[0][0].split(",")]; us=float(m[0][1])
    if not math.isfinite(us) or us<=0:raise ValueError("invalid renderer normalization")
    pivot=(0,930,0);distance=4200
    fov_s=1/math.tan(math.radians(21)); fit_radius=1150
    effective=fit_radius/radius; model_scale=effective/us
    translation=[k-effective*(c-o) for k,c,o in zip(pivot,center,origin)]
    normalized=[[v*effective for v in (x-c for x,c in zip(p,center))] for p in points]
    proof={}
    for yaw in (0,47,135,180):
        h,p=math.radians(yaw),math.radians(6)
        forward=(math.sin(h)*math.cos(p),math.sin(p),math.cos(h)*math.cos(p))
        right=(math.cos(h),0,-math.sin(h))
        up=(-math.sin(h)*math.sin(p),math.cos(p),-math.cos(h)*math.sin(p))
        xy=[];ds=[]
        for v in normalized:
            depth=distance-dot(v,forward)
            xy.append((dot(v,right)*fov_s*650/900/depth,dot(v,up)*fov_s/depth))
            ds.append(depth)
        max_xy=max(max(abs(x),abs(y)) for x,y in xy)
        if max_xy>.9 or min(ds)<=20 or max(ds)>=150000:raise ValueError("CPU fit outside viewport")
        proof[yaw]=dict(max_abs_ndc=max_xy,min_clip_distance=min(ds),max_clip_distance=max(ds))
    return dict(dex=dex,scope="CPU-projected source bind-world bounds only; GPU test pending",
                point_count=len(points),source_center_gltf=center,source_radius=radius,
                renderer_origin_gltf=origin,renderer_units=us,fitted_units=effective,
                model_scale=model_scale,model_translation=translation,proof=proof)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("asset","witness","diagnosis","out"):p.add_argument(arg,type=Path)
    a=p.parse_args()
    result=fit(a.asset,a.witness,a.diagnosis)
    with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
