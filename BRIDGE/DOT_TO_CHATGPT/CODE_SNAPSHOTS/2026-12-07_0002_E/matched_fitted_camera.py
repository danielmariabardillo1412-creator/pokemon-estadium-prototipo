"""Emit Blender camera contracts from an instrumented fitted DX11 capture."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def camera(yaw):
    az,pitch=math.radians(yaw),math.radians(6)
    f=(math.sin(az)*math.cos(pitch),math.sin(pitch),math.cos(az)*math.cos(pitch))
    eye=tuple(p+4200.*d for p,d in zip((0,930,0),f,strict=True))
    return f,eye,(math.cos(az),0.,-math.sin(az)),(
        -math.sin(az)*math.sin(pitch),math.cos(pitch),-math.cos(az)*math.sin(pitch))


def fit_matrix(yaw,s,t):
    f,eye,x,y=camera(yaw)
    lens=1/math.tan(math.radians(21)); sx=lens*650/900
    nz=(150000+20)/(150000-20)
    rows=[(x[k]*sx,y[k]*lens,-f[k]*nz,-f[k]) for k in range(3)]
    last=(-dot(x,eye)*sx,-dot(y,eye)*lens,dot(f,eye)*nz-2*150000*20/(150000-20),dot(f,eye))
    return [v*s for r in rows for v in r]+[last[i]+sum(t[j]*rows[j][i] for j in range(3)) for i in range(4)]


def run(receipt,assets):
    r,a=read(receipt),read(assets)
    src,carrier=Path(a["source"]),Path(a["glb_path"])
    if sha(src)!=r["source_sha256"] or sha(carrier)!=r["geometry_sha256"]:
        raise ValueError("unverified source/GLB")
    directory=receipt.parent
    scene=directory/"B"
    log=scene/"scene.log"
    if sha(log)!=r["B"]["log_sha256"]:
        raise ValueError("unverified log")
    parts=re.findall(r"stock_origin=([^ ]+) stock_scale=([^ ]+) matrix=(.+)$",
                     log.read_text(encoding="utf-8-sig"),re.M)
    if len(parts)!=1:
        raise ValueError("camera matrix absent")
    first=[float(x) for x in parts[0][2].split()]
    cfg=r["fit"]
    s,translation=cfg["model_scale"],cfg["model_translation"]
    model_units=s*cfg["renderer_units"]
    frames=r["B"]["frames"]
    err=max(abs(x-y) for x,y in zip(first,fit_matrix(float(frames[0]["yaw"]),s,translation),strict=True))
    if err>.004:
        raise ValueError(f"matrix formula drift: {err}")
    for frame in frames:
        label=frame["label"]
        yaw=float(frame["yaw"])
        f,eye,_,_=camera(yaw)
        dx=scene/(label+".png")
        if sha(dx)!=r["B"]["png_sha256"][label]:
            raise ValueError("DX11 image hash mismatch")
        q=dict(source=str(src),source_sha256=r["source_sha256"],carrier_sha256=r["geometry_sha256"],
            dex=r["dex"],label=label,capture=str(dx),capture_sha256=sha(dx),
            draw_modes=sorted({x["material_name"] for x in r["B"]["draws"] if x["program"]}),
            camera_first_matrix_max_error=err,first_observed_matrix=first,
            computed_matrix=fit_matrix(yaw,s,translation),
            eye_gltf=[o+(v-t)/model_units for o,v,t in
                      zip(cfg["renderer_origin"],eye,translation,strict=True)],
            look_direction_gltf=[-v for v in f],clip=[20/model_units,150000/model_units],
            vertical_fov_deg=42,resolution=[900,650],
            source_visibility={m["object"]:not m["visibility"][0] for m in a["meshes"]})
        (directory/f"{label}-Camera.json").write_text(json.dumps(q,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fit_receipt",type=Path)
    p.add_argument("asset_receipt",type=Path)
    a=p.parse_args()
    run(a.fit_receipt,a.asset_receipt)
