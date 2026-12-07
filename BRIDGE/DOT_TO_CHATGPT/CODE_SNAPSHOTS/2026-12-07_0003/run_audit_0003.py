"""Capture three controls and certify draw identities for each actual frame."""
import csv, json, os, re, subprocess, sys
from pathlib import Path
from PIL import Image
from instrument_0003 import *

sys.path.insert(0,str(CONT/"BiochaoReusePilot"))


ANGLES=(0,47,135,180)
DRAW=re.compile(r"^\[qa-draw\] dex=(\d+) tick=(\d+) node=(\d+) mesh=(\d+) primitive=(\d+) material=(\d+) program=(\d+) count=(\d+) indexed=([01])$",re.M)

def expected(doc, visibility, programs):
    found, excluded, visited = {}, [], set()
    def visit(i):
        if i in visited: raise ValueError("unverified node not unique in scene")
        visited.add(i)
        n=doc["nodes"][i]
        for j in n.get("children",[]): visit(j)
        if "mesh" not in n:return
        if n.get("name") not in visibility: raise ValueError("missing source visibility")
        m=n["mesh"]
        for p,q in enumerate(doc["meshes"][m]["primitives"]):
            material=q["material"]; md=doc["materials"][material]
            acc=q.get("indices",q["attributes"]["POSITION"])
            name=md["name"]
            row=dict(node=i,mesh=m,primitive=p,material=material,material_name=name,
                  count=doc["accessors"][acc]["count"],indexed=int("indices" in q),accessor=acc,
                  program=programs.get(name,0),mode=q.get("mode",4),alpha=md.get("alphaMode","OPAQUE"),
                  cutoff=md.get("alphaCutoff",0.5),double_sided=md.get("doubleSided",False),
                  visibility=bool(visibility[n["name"]]))
            if not row["visibility"]:excluded.append(row);continue
            if row["mode"]!=4 or not row["program"]:raise ValueError("unsupported expected draw")
            found[(i,m,p)]=row
    for i in doc["scenes"][doc.get("scene",0)]["nodes"]:visit(i)
    if not found: raise ValueError("empty expected")
    return found,excluded

def strict_rows(exp, draws):
    real={}
    for d in draws:
        key=tuple(d[k] for k in ("node","mesh","primitive"))
        if key in real: raise ValueError("duplicate draw")
        if key not in exp: raise ValueError("unexpected draw")
        for k in ("material","count","indexed","program"):
            if d[k]!=exp[key][k] or (k=="program" and not d[k]):raise ValueError("different "+k)
        real[key]=d
    if real.keys()!=exp.keys():raise ValueError("missing draw")
    return real

def kv(parts):return dict(p.split("=",1) for p in parts)
def parse_camera(log):
    out={}
    for line in log.splitlines():
        p=line.split()
        if p and p[0]=="[qa-frame]":
            q=kv(p[1:9]); data=list(map(float,p[9:]))
            if q["label"] in out or len(data)!=48:raise ValueError("duplicate or malformed frame")
            out[q["label"]]=dict(q,model=data[:16],view=data[16:32],projection=data[32:])
    if set(out)!={f"{i}_0" for i in range(4)}:raise ValueError("exact four observed frames required")
    return out

def local_asset(dex,pin):
    baseline=OLD/NAMES[dex]
    q=read(baseline/"0_0-Camera.json")
    source=Path(q["source"])
    h=pin["geometry_sha256"]
    possibilities=[baseline/"Viewport.json",*DATA.glob(f"Phase03/Models/{dex:03}/*/*.json"),DATA/"Source"/f"{dex:03}.json"]
    # Use the exact captured contract hash, not the current default export.
    for p in possibilities:
        if p.is_file():
            a=read(p)
            if a.get("glb",{}).get("sha256")==h:
                glb=Path(a["glb_path"])
                if sha(glb)==h and sha(source)==q["source_sha256"]:return glb,source,q["source_visibility"]
    for p in (DATA/"Phase03/Models"/f"{dex:03}",DATA/"Source",DATA/"ReuseSources",DATA/"Phase03C",baseline):
        for glb in p.rglob(f"*{dex:03}*.glb"):
            if sha(glb)==h and sha(source)==q["source_sha256"]:return glb,source,q["source_visibility"]
    raise ValueError(f"{dex}: exact fitted GLB needs locating: {h}")

def capture(dex,mode,bundle=WORK):
    if mode not in ("coverage","geometry","id","coverage_one","id_one","filter_one"):raise ValueError("unknown audit pass")
    base=OLD/NAMES[dex]; baseline=read(base/"FitDrawEvidence.json")
    root=bundle/f"{dex:03}-{mode}"; build=bundle/("BuildFilter010" if mode=="filter_one" and dex==10 else f"BuildId{dex:03}" if mode in ("id","id_one") else f"Build{dex:03}"); host=bundle/("HostOne" if mode in ("coverage_one","id_one","filter_one") else "Host")
    glb,source,visibility=local_asset(dex,baseline)
    pins=dict(read(host/"Pin.json"),**read(build/"Pin.json"),glb=sha(glb),blender=sha(source))
    exe,dll=host/"audit.exe",build/"audit.dll"
    if sha(exe)!=pins["host"] or sha(dll)!=pins["dll"]:raise ValueError("runtime pin mismatch")
    blob=glb.read_bytes()
    doc=json.loads(blob[20:20+int.from_bytes(blob[12:16],"little")])
    exp,exclusions=expected(doc,visibility,pins["programs"])
    from compare_family import v
    env=v.stage(root,[dict(dex=dex,path=str(glb),sha256=pins["glb"],clip={})])
    env.pop("PORT_HD_IRIS_AUDIT",None)
    fit=baseline["fit"]
    env.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",
        PORT_HD_QA_FRAME_FIT=" ".join(map(str,[dex,fit["model_scale"],*fit["model_translation"]])),
        PORT_HD_BIOCHAO_MAPS=str(build/"raw"),PORT_HD_BIOCHAO_VISIBILITY="offline")
    if mode=="geometry":env["PORT_HD_QA_GEOMETRY"]="1"
    if mode in ("id","id_one"):env["PORT_HD_QA_MATERIAL_ID"]="1"
    (root/"shared.plan").write_text("".join(f"{i}_0 {dex} 0 0 0 0 0 {angle} 0 0 0 0\n"
                                        for i,angle in enumerate(ANGLES)),encoding="ascii")
    with (root/"scene.log").open("xb") as f:
        subprocess.run([str(exe),str(root),str(dll),"hidden"],env=env,cwd=root,
            stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    log=(root/"scene.log").read_text()
    if "audit-draw-rejected" in log:raise ValueError("renderer refused draw")
    camera=parse_camera(log)
    target=kv(next(l for l in log.splitlines() if l.startswith("[qa-target] ")).split()[1:])
    w,h=int(target["width"]),int(target["height"])
    draws=[dict(zip("dex tick node mesh primitive material program count indexed".split(),
              map(int,d),strict=True)) for d in DRAW.findall(log)]
    bounds, states = {}, {}
    for line in log.splitlines():
        p=line.split()
        if not p or p[0] not in ("[qa-bound]","[qa-state]"):continue
        row=kv(p[1:(7 if p[0]=="[qa-bound]" else 19)])
        key=tuple(int(row[k]) for k in ("tick","node","mesh","primitive"))
        target_dict=bounds if p[0]=="[qa-bound]" else states
        if key in target_dict:raise ValueError("duplicate state/binding")
        data=p[(7 if p[0]=="[qa-bound]" else 19):]
        if p[0]=="[qa-bound]": row["shader_matrix"]=list(map(float,data))
        else: row["srv_sampler_slots"]=data
        target_dict[key]=row
    with (root/"frames.tsv").open() as f:
        frames=list(csv.DictReader(f,delimiter="\t"))
    if len(frames)!=4 or {x["label"] for x in frames}!=set(camera):raise ValueError("wrong captured frames")
    if {d["tick"] for d in draws}!={int(q["tick"]) for q in camera.values()}:raise ValueError("unlinked draw")
    result=[]
    for i,rec in enumerate(frames):
        label=f"{i}_0";q=camera[label];tick=int(q["tick"])
        if (rec["label"],int(rec["epoch"]),float(rec["yaw"]),float(q["applied"]),float(q["requested"]),int(q["dex"]))!=(label,tick,ANGLES[i],ANGLES[i],ANGLES[i],dex):
            raise ValueError("capture/tick/yaw mismatch")
        real=strict_rows(exp,[d for d in draws if d["tick"]==tick and d["dex"]==dex])
        row=dict(label=label,tick=tick,yaw=ANGLES[i],camera=q,expected=list(exp.values()),draws=[])
        matrices=[]
        for k,d in real.items():
            b=bounds[(tick,*k)]; state=states[(tick,*k)]
            matrices.append(b["shader_matrix"]);row["draws"].append(dict(d,binding=b,state=state,
               first_index=0 if d["indexed"] else None,index_offset=0 if d["indexed"] else None,
               base_vertex=0 if d["indexed"] else None,index_format="R32_UINT" if d["indexed"] else None))
        if any(m!=matrices[0] for m in matrices):raise ValueError("per-primitive matrices differ")
        f=root/(label+".rgba"); pixels=f.read_bytes()
        if len(pixels)!=w*h*4 or not any(pixels[3::4]):raise ValueError("empty or incomplete RGBA")
        Image.frombytes("RGBA",(w,h),pixels).save(root/(label+".png"))
        row.update(rgba_sha256=sha(f),png_sha256=sha(root/(label+".png")))
        result.append(row)
    if any(sha(p)!=pins[k] for k,p in (("host",exe),("dll",dll),("glb",glb),("blender",source))):
        raise ValueError("inputs changed during capture")
    (root/"Receipt.json").write_text(json.dumps(dict(dex=dex,pass_type=mode,pins=pins,
        format=target,excluded=exclusions,log_sha256=sha(root/"scene.log"),views=result),indent=2)+"\n")
    print(f"{dex:03} {mode}: 4 captures {len(draws)} draw calls",flush=True)

if __name__=="__main__":
    capture(int(sys.argv[1]),sys.argv[2])
