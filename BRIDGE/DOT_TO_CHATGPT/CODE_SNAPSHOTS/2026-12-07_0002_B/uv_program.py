"""Small, strict UV evaluator for active UV, point Mapping, channel joins and ping-pong."""
import math
def require(ok,msg):
    if not ok:raise ValueError(msg)
def vec(v):
    require(len(v)==3 and all(isinstance(x,(int,float)) and math.isfinite(x) for x in v),"invalid UV vector")
    return list(v)
def build(doc, material, texture):
    contract=doc["verified_contract"]
    m,meta=material,contract["materials"][material["name"]]["graph"]
    binding=doc.get("verified_uv0")
    require(binding is True or isinstance(binding,list) and material["name"] in binding,"active Blender UV not verified against TEXCOORD_0")
    def tree(t,r,parent=None):
        require(not r["action"] and not r["driver_count"] and not r.get("nla_tracks",0),"animated UV dependencies")
        nodes={n["name"]:n for n in t["nodes"]}
        keys={n["name"]:n for n in r["nodes"]}
        links={}
        for link in t["links"]:
            target=tuple(link["target"][:2])
            require(target not in links,"ambiguous UV link")
            links[target]=link["source"][:2]
        def inp(n,i,seen):
            if (n,i) in links:return output(*links[(n,i)],seen)
            vals=[x["value"] for x in nodes[n]["inputs"] if x["enabled"] and x["id"]==i and not x["linked"]]
            require(len(vals)==1,"unresolved UV socket")
            return vals[0]
        def output(n,i,seen):
            require((n,i) not in seen and len(seen)<32,"cyclic UV graph")
            seen=seen|{(n,i)}
            h=nodes[n]; typ=h["type"]; spec=keys[n]
            require(not h["mute"] and spec["type"]==typ,"unverified UV operation")
            def I(s):return inp(n,s,seen)
            if typ=="ShaderNodeTexCoord" and i=="UV":return [["uv",0],["uv",1],0]
            if typ=="ShaderNodeMapping" and i=="Vector":
                require(spec["key"].get("vector_type")=="POINT","unsupported UV mapping type")
                require(vec(I("Rotation"))==[0,0,0],"unsupported UV rotation")
                v=I("Vector");s=vec(I("Scale"));t=vec(I("Location"))
                return [["affine",a,b,c] for a,b,c in zip(v,s,t,strict=True)]
            if typ=="ShaderNodeSeparateXYZ" and i in "XYZ":return I("Vector")["XYZ".index(i)]
            if typ=="ShaderNodeCombineXYZ" and i=="Vector":return [I(k) for k in "XYZ"]
            if typ=="ShaderNodeMath" and i=="Value" and h.get("operation")=="PINGPONG":
                length=I("Value_001");require(isinstance(length,(int,float)) and 0<length<1e6,"unsupported ping-pong length")
                return ["ping",I("Value"),length,bool(spec["key"].get("use_clamp"))]
            if typ=="NodeGroupInput" and parent:return parent(i)
            if typ=="ShaderNodeGroup" and not parent:
                k=h["group"];g=doc["groups"][k];rg=contract["groups"][k]
                active=[x["name"] for x in rg["nodes"] if x["type"]=="NodeGroupOutput" and x["key"].get("is_active_output")]
                require(len(active)==1,"ambiguous UV group outputs")
                return tree(g,rg,lambda j:inp(n,j,seen))(active[0],i,seen)
            raise ValueError(f"unsupported UV node {typ}:{i}")
        return inp
    v=tree(m,meta)(texture,"Vector",set())
    require(isinstance(v,list) and len(v)==3,"UV graph did not produce XYZ")
    return v[:2]
def hlsl(program):
    def f(x):
        if isinstance(x,(int,float)):
            require(math.isfinite(x),"nonfinite UV")
            return f"{x:.12e}"
        op,*a=x
        if op=="uv":return ("o.uv0.x","(1.0-o.uv0.y)")[a[0]]
        if op=="affine":return f"({f(a[0])}*{f(a[1])}+{f(a[2])})"
        if op=="ping":
            y=f"BioPing({f(a[0])},{f(a[1])})"
            return f"saturate({y})" if a[2] else y
        raise ValueError("unrecognized UV program")
    return f"float2({f(program[0])},1.0-{f(program[1])})"
