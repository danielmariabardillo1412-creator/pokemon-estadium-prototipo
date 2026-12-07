"""Diagnostic matrix: material counts, UV sets, UV corners and position variants."""
import collections,json,struct,sys
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/"BiochaoPhase03B"))
from run import LAB, OUT, read, save, sha
from compile_graph import DEFAULT
C=OUT.with_name("Phase03C")/"ChannelDiagnosis"
def key(v):return tuple(round(float(x),4) or 0. for x in v)
def uv(v):return key((v[0],1-v[1]))
def xyz(v):return key((v[0],v[2],-v[1]))
def measure(doc, carrier):
    blob=carrier.read_bytes()
    size=struct.unpack_from("<I",blob,12)[0]
    j=json.loads(blob[20:20+size]);start=28+size
    def load(i):
        a=j["accessors"][i]; v=j["bufferViews"][a["bufferView"]]
        assert v["buffer"]==0 and not a.get("sparse") and not a.get("normalized")
        fmt="<"+{5121:"B",5123:"H",5125:"I",5126:"f"}[a["componentType"]]*{"SCALAR":1,"VEC2":2,"VEC3":3}[a["type"]]
        b=start+v.get("byteOffset",0)+a.get("byteOffset",0)
        step=v.get("byteStride",struct.calcsize(fmt))
        return [struct.unpack_from(fmt,blob,b+step*k) for k in range(a["count"])]
    def similarity(x,y):
        return dict(source=len(x),carrier=len(y),shared=len(x&y))
    out=[]
    for n in j["nodes"]:
        if "mesh" not in n:continue
        name=n.get("name")
        record=dict(object=name,source_found=name in doc["objects"],materials=[])
        out.append(record)
        if not record["source_found"]:continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            at=p["attributes"]
            if p.get("mode",4)!=4:continue
            co=[key(v) for v in load(at["POSITION"])]
            ix=[x[0] for x in load(p["indices"])] if "indices" in p else list(range(len(co)))
            count=len(ix)//3
            mat=j["materials"][p["material"]]["name"]
            q=dict(material=mat,gltf_triangles=count,channels=[])
            record["materials"].append(q)
            for sem,k in sorted(at.items()):
                if not sem.startswith("TEXCOORD_"):continue
                guv=[key(v) for v in load(k)]
                gt={tuple(sorted(guv[j] for j in ix[t:t+3])) for t in range(0,len(ix),3)}
                gc={guv[j] for j in ix}
                gp={co[j] for j in ix}
                gxy={(*co[j],*guv[j]) for j in ix}
                for space,mesh in doc["objects"][name].items():
                    tids=[i for i,m in enumerate(mesh["materials"]) if m==mat]
                    for layer,raw in mesh["layers"].items():
                        ref=[uv(x) for x in raw["coordinates"]]
                        tri=[raw["triangle_loops"][i] for i in tids]
                        if not tri:continue
                        st={tuple(sorted(ref[k] for k in t)) for t in tri}
                        sc={ref[k] for t in tri for k in t}
                        pos={}
                        for mode in ("vertices","world"):
                            made=[xyz(v) for v in mesh[mode]]
                            ps={made[j] for t in tids for j in mesh["triangles"][t]}
                            pairs={(*made[vi],*ref[corner]) for t in tids for vi,corner in
                                   zip(mesh["triangles"][t],raw["triangle_loops"][t],strict=True)}
                            pos[mode]=dict(positions=similarity(ps,gp),pairing=similarity(pairs,gxy))
                        q["channels"].append(dict(semantic=sem,geometry=space,source_layer=layer,
                            active_render=raw["active_render"],active_edit=raw["active_edit"],source_triangles=len(tids),
                            uv_values=similarity(sc,gc),uv_triangles=similarity(st,gt),positions=pos))
    return out

if __name__=="__main__":
    for f in sorted(C.glob("[0-9][0-9][0-9].json")):
        d=int(f.stem)
        doc=read(f)
        if d==109:carrier=DEFAULT.parent/"109.glb"
        else:
            row=read(LAB/"Models"/f"{d:03}"/"Result.json"); root=Path(row["folder"])
            assert doc["source_sha"]==read(root/"MaterialSidecar.json")["source_sha256"]
            carrier=root/"Asset.glb"
        if not carrier.is_file():continue
        model=measure(doc,carrier)
        save(C/f"{d:03}-matrix.json",dict(source_sha=doc["source_sha"],carrier_sha=sha(carrier),objects=model))
        p=[x for o in model for m in o["materials"] for x in m["channels"] if x["geometry"]=="original" and x["active_render"]]
        same=lambda a: a["source"]==a["carrier"]==a["shared"] and a["shared"]>0
        print(d,"primitives",sum(len(o["materials"]) for o in model),"active source UV-only exact",sum(same(x["uv_triangles"]) for x in p),
              "active source UV+local position exact",sum(same(x["positions"]["vertices"]["pairing"]) for x in p),
              "active source UV+world position exact",sum(same(x["positions"]["world"]["pairing"]) for x in p),flush=True)
