"""Prepare a pinned bind-pose camera from an existing Route B DX11 receipt."""
import argparse, csv, hashlib, json, math, re
from pathlib import Path

def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def load(path): return json.loads(path.read_text(encoding="utf-8-sig"))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def prepare(asset, witness, label):
    a=load(asset); w=load(witness); path=Path(w["receipt"]).resolve(); r=load(path)
    if w["status"]!="candidate_dx11" or int(a["dex"])!=int(r["dex"]) or r["clip_indices"]:
        raise ValueError("This comparator requires a certified bind-pose diagnostic capture")
    build=load(path.parent/"RouteB_Build.json")
    src=Path(a["source"]); carrier=Path(a["glb_path"])
    if (sha(src)!=a["source_sha256"] or sha(carrier)!=r["geometry_sha"]
        or build["geometry_sha"]!=r["geometry_sha"] or sha(Path(build["dll"]))!=build["dll_sha"]):
        raise ValueError("source, carrier or DLL hash mismatch")
    scene=path.parent/"B"
    logs=(scene/"scene.log").read_text()
    m=re.findall(r"stock_origin=([^ ]+) stock_scale=([^ ]+) matrix=(.+)$",logs,re.M)
    if len(m)!=1: raise ValueError("could not identify unique DX11 normalization/matrix")
    origin=[float(x) for x in m[0][0].split(",")]; scale=float(m[0][1])
    matrix=[float(x) for x in m[0][2].split()]
    shots=list(csv.DictReader((scene/"frames.tsv").open(),delimiter="\t"))
    shots=[q for q in shots if not any(float(q[k]) for k in ("dex1","role","fraction","x_sep","z_sep","gas_enable"))]
    if not shots:raise ValueError("no eligible bind-pose single-actor capture")
    pitch=math.radians(6)
    pivot=(0.,930.,0.)
    def camera(yaw):
        az=math.radians(yaw)
        f=(math.sin(az)*math.cos(pitch),math.sin(pitch),math.cos(az)*math.cos(pitch))
        eye=tuple(p+4200.*d for p,d in zip(pivot,f))
        x=(math.cos(az),0.,-math.sin(az))
        y=(-math.sin(az)*math.sin(pitch),math.cos(pitch),-math.cos(az)*math.sin(pitch))
        return f,eye,x,y
    f,eye,x,y=camera(float(shots[0]["yaw"]))
    lens=1/math.tan(math.radians(21)); sx=lens*650/900
    nz=(150000+20)/(150000-20)
    computed=[(x[k]*sx,y[k]*lens,-f[k]*nz,-f[k]) for k in range(3)]
    computed.append((-dot(x,eye)*sx,-dot(y,eye)*lens,dot(f,eye)*nz-2*150000*20/(150000-20),dot(f,eye)))
    err=max(abs(y-z) for y,z in zip(sum(computed,()),matrix,strict=True))
    if err>.004:raise ValueError(f"DX11 camera formula drift {err}")
    q=next(q for q in shots if q["label"]==label)
    f,eye,_,_=camera(float(q["yaw"]))
    result=dict(source=str(src),source_sha256=sha(src),carrier_sha256=sha(carrier),dex=int(a["dex"]),
        capture=str(scene/(label+".png")),capture_sha256=sha(scene/(label+".png")),
        label=label,scope="Bind/rest, base color only. No visual approval from this contract.",
        draw_modes=list(r["visible_graph_programs"]),camera_first_matrix_max_error=err,
        eye_gltf=[v/scale+p for v,p in zip(eye,origin)],look_direction_gltf=[-v for v in f],
        clip=[20/scale,150000/scale],vertical_fov_deg=42,resolution=[900,650],
        source_visibility={m["object"]:not m["visibility"][0] for m in a["meshes"]})
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("asset","witness","out"):p.add_argument(arg,type=Path)
    p.add_argument("--label",default="0_0")
    a=p.parse_args()
    result=prepare(a.asset,a.witness,a.label)
    with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2)
