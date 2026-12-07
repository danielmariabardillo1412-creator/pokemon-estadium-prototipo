import hashlib,json,struct
def verified(carrier,contract):
    """Match the entire per-mesh set of source corner UVs to raw GLB UV0.
    A necessary binding check; set equality alone does not certify interpolated
    UVs per triangle or how they appear during animation.
    """
    raw=carrier.read_bytes()
    size=struct.unpack_from("<I",raw,12)[0]
    j=json.loads(raw[20:20+size])
    start=28+size
    original={x["object"]:x["uv_witness"] for x in contract["objects"]}
    tested=0
    for n in j["nodes"]:
        if "mesh" not in n:continue
        pin=original.get(n.get("name"))
        if not pin:return False
        coords=set()
        for p in j["meshes"][n["mesh"]]["primitives"]:
            ix=p["attributes"].get("TEXCOORD_0")
            if ix is None:return False
            a=j["accessors"][ix]
            if a["componentType"]!=5126 or a["type"]!="VEC2" or a.get("sparse"):return False
            v=j["bufferViews"][a["bufferView"]]
            if v.get("buffer",0)!=0:return False
            base=start+v.get("byteOffset",0)+a.get("byteOffset",0)
            step=v.get("byteStride",8)
            for i in range(a["count"]):coords.add(tuple(round(f,4) or 0.0 for f in struct.unpack_from("<ff",raw,base+i*step)))
        if pin["count"]!=len(coords) or hashlib.sha256(json.dumps(sorted(coords)).encode()).hexdigest()!=pin["sha"]:
            return False
        tested+=1
    return tested>0

def verify_primitive_uv0(carrier,contract,per_material=False):
    """Match CPU triangle provenance, material and local POSITION/UV0 pairing."""
    raw=carrier.read_bytes()
    if raw[:4]!=b"glTF":return False
    size=struct.unpack_from("<I",raw,12)[0]
    j=json.loads(raw[20:20+size])
    begin=28+size
    original={x["object"]:x.get("primitive_witness") for x in contract["objects"]}
    def access(i,shape,dims,formats):
        a=j["accessors"][i]
        if a["type"]!=shape or a["componentType"] not in formats or a.get("sparse"):raise ValueError("unsupported accessor")
        v=j["bufferViews"][a["bufferView"]]
        if v.get("buffer",0)!=0 or v.get("extensions"):raise ValueError("unsupported buffer")
        fmt="<"+formats[a["componentType"]]*dims
        base=begin+v.get("byteOffset",0)+a.get("byteOffset",0)
        step=v.get("byteStride",struct.calcsize(fmt))
        end=begin+v.get("byteOffset",0)+v["byteLength"]
        if a["count"] and (base+(a["count"]-1)*step+struct.calcsize(fmt)>end):raise ValueError("invalid view")
        return [struct.unpack_from(fmt,raw,base+i*step) for i in range(a["count"])]
    seen=set()
    examined=set(); mismatches=set()
    for n in (n for n in j["nodes"] if "mesh" in n):
        name=n.get("name")
        pin=original.get(name)
        if not pin or name in seen:return False
        seen.add(name)
        got={}
        for p in j["meshes"][n["mesh"]]["primitives"]:
            at=p["attributes"]
            if p.get("mode",4)!=4:return False
            xyz=access(at["POSITION"],"VEC3",3,{5126:"f"})
            uv=access(at["TEXCOORD_0"],"VEC2",2,{5126:"f"})
            if len(xyz)!=len(uv):return False
            vertices=[tuple(round(f,4) or 0.0 for f in (*a,*b)) for a,b in zip(xyz,uv,strict=True)]
            ix=[a[0] for a in access(p["indices"],"SCALAR",1,{5121:"B",5123:"H",5125:"I"})] if "indices" in p else list(range(len(xyz)))
            if len(ix)%3:return False
            m=j["materials"][p["material"]]["name"]
            got.setdefault(m,[]).extend(tuple(sorted(vertices[k] for k in ix[i:i+3])) for i in range(0,len(ix),3))
        if set(got)!=set(pin["materials"]) and not per_material:return False
        examined.update(got)
        for mat,keys in got.items():
            ref=pin["materials"].get(mat)
            if ref is None or ref["count"]!=len(keys) or hashlib.sha256(json.dumps(sorted(keys)).encode()).hexdigest()!=ref["sha"]:
                if not per_material:return False
                mismatches.add(mat)
    return sorted(examined-mismatches) if per_material else bool(seen)
