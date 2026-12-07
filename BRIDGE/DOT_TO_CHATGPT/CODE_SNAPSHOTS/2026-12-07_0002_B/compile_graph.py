"""Compile a supported Blender material subgraph into typed GPU eval code and CPU witness."""
import argparse,hashlib,json,math,re,sys
from pathlib import Path
from PIL import Image
from uv_program import build as uv_program
from active_material_output import material_output
D=Path(__file__).parent.resolve()
DEFAULT=Path("F:/StadionLab/StadiumHD_Biochao_Audit/Source/KoffingMaps")
RESULT=Path("F:/StadionLab/StadiumHD_Biochao_Audit/MaterialGraph")
V_VERSION="Blender 5.1.2 GPU material preview semantics"
URL="https://github.com/blender/blender/blob/v5.1.2"
def ck(q,msg):
    if not q:raise ValueError(msg)
def assert_num(v):
    ck(type(v) in (float,int) and math.isfinite(v),"nonfinite constant")
    return float(v)
def fmt(x):return format(x,".10g")+(".0" if float(x).is_integer() and abs(x)<1e9 else "")
def const(v):
    if isinstance(v,list):return ("v",[assert_num(x) for x in v])
    return ("f",assert_num(v))
def fl(v):return ("f",v)
def gray(n):
    k=n[0]
    return k=="v" and n[1][0]==n[1][1]==n[1][2] or k=="gray" or k=="value" and gray(n[1])
def scalar(n):
    if n[0] in ("f","get","luma"):return n
    ck(gray(n),"unauthenticated non-gray color-to-scalar conversion")
    if n[0]=="v":return fl(n[1][0])
    if n[0]=="gray":return n[1]
    return ("get",n,0)
def color(n):
    return ("gray",n) if n[0] in ("f","get","luma") else n
class Graph:
    def __init__(self,m,doc,parent=None):
        self.nodes={n["name"]:n for n in m["nodes"]};self.M=m;self.slots=[];self.doc=doc;self.refs={}
        ck(len(self.nodes)==len(m["nodes"]),"duplicate node name")
        self.parent=parent
        if parent: self.refs,self.slots=parent[0].refs,parent[0].slots
        self.links={}
        self.source_ids={}
        for l in m["links"]:
            t=(l["target"][0],l["target"][2]);s=(l["source"][0],l["source"][2])
            ck(t not in self.links,"unsupported multi-link socket")
            self.links[t]=s
            self.source_ids[t]=l["source"][1]
    def scalar(self,v):
        if self.doc.get("verified_ocio_luma") and v[0] not in ("f","get","luma") and not gray(v):
            ck(v[0] in ("tex","value","combine","mix","mix_rgba","preserve_rgb","premultiply") or
               v[0]=="v" and len(v[1])==4,"unsupported non-color to scalar conversion")
            return ("luma",v,self.doc["verified_ocio_luma"])
        return scalar(v)
    def n(self,name):return self.nodes[name]
    def d(self,name,field):
        ins=[i for i in self.n(name)["inputs"] if i["name"]==field and i["enabled"]]
        ck(len(ins)==1 and not ins[0]["linked"],f"missing/default ambiguity: {name}:{field}")
        return ins[0]["value"]
    def input(self,name,field,stack=()):
        key=(name,field)
        if key not in self.links:return const(self.d(name,field))
        source_name,source_socket=self.links[key]
        if self.n(source_name)["type"]=="NodeGroupInput":
            ck(self.parent is not None,"unbound group socket")
            parent,instance=self.parent
            inputs=[i for i in parent.n(instance)["inputs"] if i["id"]==self.source_ids[key] and i["enabled"]]
            ck(len(inputs)==1,"missing authored group input")
            ck(sum(i["name"]==inputs[0]["name"] and i["enabled"] for i in parent.n(instance)["inputs"])==1,"ambiguous group input label")
            v=parent.input(instance,inputs[0]["name"])
            default=inputs[0]["value"]
            if type(default) in (float,int):return self.scalar(v)
            if isinstance(default,list) and len(default)==4:return color(v)
            ck(v[0]=="v" and len(v[1])==3,"unsupported group input conversion")
            return v
        return self.output(source_name,source_socket,stack)
    def output(self,name,socket,stack=()):
        key=(name,socket);ck(key not in stack,"cyclic graph");stack=(*stack,key)
        n=self.n(name);ty=n["type"];ck(not n["mute"],"muted nodes unsupported")
        f=lambda k:self.input(name,k,stack)
        if ty=="NodeReroute" and self.doc.get("route_b_groups"):
            inputs=[key for key in self.links if key[0]==name]
            ck(len(inputs)==1,"unresolved reroute")
            return f(inputs[0][1])
        if ty=="ShaderNodeTexImage":
            uv=self.doc.get("verified_texture_uv",{}).get(self.M["name"],{}).get(name)
            program=None
            gate=self.doc.get("verified_uv0")
            if (name,"Vector") in self.links and uv is None and (gate is True or isinstance(gate,list) and self.M["name"] in gate) and not self.parent:
                program=uv_program(self.doc,self.M,name)
            ck(socket in ("Color","Alpha") and n.get("projection")=="FLAT" and
               ((name,"Vector") not in self.links or uv is not None or program is not None),"unsupported texture projection, UV source or socket")
            if uv is not None:
                ck((name,"Vector") in self.links and uv["input_uv"]=="active_render" and uv["texture"]==n["image"]
                   and uv["address"]==["REPEAT","REPEAT"] and uv["filter"]=="LINEAR"
                   and n["interpolation"]=="Linear" and n["extension"]=="REPEAT","certified UV binding no longer matches")
                ck(len(uv["dx11_row_major_affine"])==6 and all(math.isfinite(x) for x in uv["dx11_row_major_affine"]),
                   "invalid UV affine")
                ck(uv["post_affine"]["operation"]=="PINGPONG" and uv["post_affine"]["axis"]=="U"
                   and uv["post_affine"]["length"]>0,"unsupported certified UV operation")
            if n["image"] is None: return const([0.,0.,0.,0.]) if socket=="Color" else fl(0.)
            image=self.doc["images"].get(n["image"])
            ck(image and image["colorspace"] in ("sRGB","Non-Color") and n.get("interpolation") in ("Linear","Closest") and
               n.get("extension") in ("REPEAT","MIRROR","EXTEND","CLIP"),"unrecognized/missing packed image or sampler")
            if name not in self.refs:
                self.refs[name]=len(self.slots);self.slots.append(dict(**image,image=n["image"],node=name,filter=n["interpolation"],address=n["extension"],
                    **({"uv_affine":uv["dx11_row_major_affine"],"uv_post":uv["post_affine"]} if uv else {}),
                    **({"uv_program":program} if program is not None else {})))
            code=("tex",self.refs[name])
            if socket=="Alpha":return ("get",code,3)
            # PIL/DX11 store unassociated RGBA source. Blender viewport uses straight RGB
            # when Alpha is separately consumed, or the image is tagged data.
            separate=any(l==(name,"Alpha") for l in self.links.values())
            ck(image["alpha"] in ("STRAIGHT","CHANNEL_PACKED","NONE"),"unsupported image alpha interpretation")
            if image["colorspace"]=="Non-Color" or image["alpha"] in ("CHANNEL_PACKED","NONE") or separate:
                return ("preserve_rgb",code)
            return ("premultiply",code)
        if ty=="ShaderNodeHueSaturation":
            ck(socket=="Color" and all(self.d(name,k)==v for k,v in (("Hue",.5),("Saturation",1),("Factor",1))),
               "only neutral HSV with gain is supported")
            gain=assert_num(self.d(name,"Value"));ck(gain>=0,"negative gain")
            return ("value",color(f("Color")),gain)
        if ty=="ShaderNodeSeparateColor":
            ck(n["mode"]=="RGB" and socket in ("Red","Green","Blue"),"unsupported color separation")
            return ("get",color(f("Color")),("Red","Green","Blue").index(socket))
        if ty=="ShaderNodeCombineColor":
            ck(n["mode"]=="RGB" and socket=="Color","unsupported color combination")
            return ("combine",*[self.scalar(f(ch)) for ch in ("Red","Green","Blue")])
        if ty=="ShaderNodeMix" and "verified_contract" in self.doc:
            bucket=self.doc["verified_contract"]["materials"].get(self.M["name"])
            ck(self.parent is None and bucket,"unverified nested Mix")
            nodes=[r for r in bucket["graph"]["nodes"] if r["name"]==name and r["type"]==ty]
            ck(len(nodes)==1,"unverified Mix node")
            meta=nodes[0]; k=meta["key"]
            ck(socket=="Result" and n["data_type"]=="RGBA" and n["blend_type"]==k["blend_type"]=="MIX"
               and n["factor_mode"]==k["factor_mode"]=="UNIFORM","unsupported Mix operation")
            ck({q["id"] for q in meta["inputs"] if q["enabled"]}=={"A_Color","B_Color","Factor_Float"}
               and {q["id"] for q in meta["outputs"] if q["enabled"]}=={"Result_Color"},"unsupported Mix socket identity")
            ck(type(k["clamp_factor"])==bool and type(k["clamp_result"])==bool,"unverified Mix clamps")
            return ("mix_rgba",self.scalar(f("Factor")),color(f("A")),color(f("B")),k["clamp_factor"],k["clamp_result"])
        if ty=="ShaderNodeMixRGB":
            mode=n["blend_type"];ck(mode in ("MIX","MULTIPLY") and socket=="Color","unsupported color mix")
            return ("mix",mode,self.scalar(f("Factor")),color(f("Color1")),color(f("Color2")),bool(n["use_clamp"]))
        raise ValueError(f"unsupported output {ty}:{socket}")
    def compile(self):
        contract=self.doc.get("verified_contract",{})
        output_contract=contract.get("output_contract") if isinstance(contract,dict) else None
        selected=material_output(self.M["name"], self.nodes, output_contract,
                                 self.doc.get("reference_target"), self.doc.get("source_sha256"))
        o=selected["name"]
        src=self.links.get((o,"Surface"))
        ck(src and [src[0],self.source_ids[(o,"Surface")],src[1]]==selected["surface"],
           "RNA/sidecar Surface link mismatch")
        ck(not any(k[0]==o and k[1]!="Surface" for k in self.links),"additional output closure")
        actual=self.n(src[0])
        ck(not actual["mute"],"muted Surface closure")
        if actual["type"]=="ShaderNodeGroup" and self.doc.get("route_b_groups"):
            name=actual.get("group")
            group=self.doc.get("groups",{}).get(name)
            group_rna=output_contract.get("groups",{}).get(name)
            ck(group and isinstance(group_rna,dict),"missing shader group identity")
            ends=[n["name"] for n in group["nodes"] if n["type"]=="NodeGroupOutput"]
            ck(set(group_rna)==set(ends) and all(type(v) is bool for v in group_rna.values()),
               "RNA/sidecar group output mismatch")
            active=[n for n in ends if group_rna[n]]
            ck(len(active)==1,"ambiguous shader group output")
            links=[l for l in group["links"] if
                   l["target"][:2]==[active[0],self.source_ids[(o,"Surface")]]]
            ck(len(links)==1,"unresolved shader group closure")
            link=links[0]["source"]
            inner=dict(group,name=self.M["name"],render_method=self.M["render_method"],cull=self.M["cull"])
            child=Graph(inner,self.doc,(self,src[0]))
            ck(child.n(link[0])["type"]=="ShaderNodeBsdfPrincipled" and link[2]=="BSDF"
               and not child.n(link[0])["mute"],"unsupported group shader closure")
            result=child.principled(link[0])
            selected.update(group=name,group_instance=src[0],group_output=active[0],final_bsdf=link[0])
        else:
            ck(actual["type"]=="ShaderNodeBsdfPrincipled" and src[1]=="BSDF",
               "unsupported selected Surface closure "+actual["type"])
            result=self.principled(src[0])
            selected["final_bsdf"]=src[0]
        result["selected_output"]=selected
        return result
    def principled(self,name):
        base=color(self.input(name,"Base Color")); alpha=self.scalar(self.input(name,"Alpha"))
        power_ast=self.scalar(self.input(name,"Emission Strength"))
        ck(power_ast[0]=="f","dynamic emission not claimed in this profile")
        power=assert_num(power_ast[1])
        ck(power==0. or ((name,"Emission Color") not in self.links and self.d(name,"Emission Color")[:3]==[0.,0.,0.]),
           "nonzero emission not claimed in this profile")
        emission="authored zero strength" if power==0 else "unlinked authored black emission color"
        # Carry original packed normal encoding and strength, not the tangent-to-world operation.
        if (name,"Normal") not in self.links:
            ck(self.d(name,"Normal")==[0.,0.,0.],"unexpected unlinked normal override")
            return dict(base=base,alpha=alpha,normal=const([.5,.5,1.,1.]),strength=0.,emission=emission,
                        render_method=self.M["render_method"],cull=self.M["cull"],texture_slots=self.slots)
        normal_node,normal_out=self.links[(name,"Normal")];n=self.n(normal_node)
        ck(n["type"]=="ShaderNodeNormalMap" and n["space"]=="TANGENT" and normal_out=="Normal" and not n["mute"],
           "unsupported normal mapping")
        normal=color(self.input(normal_node,"Color"));strength=assert_num(self.d(normal_node,"Strength"))
        return dict(base=base,alpha=alpha,normal=normal,strength=strength,emission=emission,
                    render_method=self.M["render_method"],cull=self.M["cull"],texture_slots=self.slots)
def H(n):
    k,*z=n
    if k=="v":return 'float4('+",".join(map(fmt,z[0]))+')'
    if k=="f":return fmt(z[0])
    if k=="tex":return f"t{z[0]}"
    if k=="luma":return f"dot(({H(z[0])}).rgb,float3({chr(44).join(map(fmt,z[1]))}))"
    if k=="get":return f"({H(z[0])}).{'rgba'[z[1]]}"
    if k=="gray":
       v=H(z[0]);return f"float4({v},{v},{v},1.0)"
    if k=="value":return f"BioGain({H(z[0])},{fmt(z[1])})"
    if k in ("preserve_rgb","premultiply"):return f"Bio{'Clear' if k=='preserve_rgb' else 'Premul'}({H(z[0])})"
    if k=="combine":return "float4("+",".join(map(H,z))+",1.0)"
    if k=="mix_rgba":
        f,a,b,cf,co=z
        factor=f"saturate({H(f)})" if cf else H(f)
        v=f"lerp({H(a)},{H(b)},{factor})"
        return f"saturate({v})" if co else v
    if k=="mix":
        mode,f,a,b,cl=z
        d=f"BioMix({H(f)},{H(a)},{H(b)},{'true' if mode=='MULTIPLY' else 'false'})"
        return f"BioClampRGB({d})" if cl else d
    raise ValueError(k)
def E(n,ts):
    k,*z=n
    ev=lambda v:E(v,ts)
    if k in ("v","f"):return z[0]
    if k=="tex":return ts[z[0]]
    if k=="luma":return sum(a*b for a,b in zip(ev(z[0])[:3],z[1],strict=True))
    if k=="get":return ev(z[0])[z[1]]
    if k=="gray":return [ev(z[0])]*3+[1.]
    if k=="value":
        u=ev(z[0]);return [*(x*z[1] for x in u[:3]),u[3]]
    if k=="preserve_rgb":return [*ev(z[0])[:3],1.]
    if k=="premultiply":
        q=ev(z[0]);return [*(x*q[3] for x in q[:3]),1.]
    if k=="combine":return [*map(ev,z),1.]
    if k=="mix_rgba":
        f,a,b,cf,co=z
        sat=lambda x:max(0,min(1,x))
        factor=sat(ev(f)) if cf else ev(f)
        values=[x+(y-x)*factor for x,y in zip(ev(a),ev(b),strict=True)]
        return [sat(x) for x in values] if co else values
    if k=="mix":
        mode,f,a,b,cl=z
        sat=lambda x:max(0,min(1,x))
        f=sat(ev(f));a,b=map(ev,(a,b))
        out=[(1-f)*x+f*(x*y if mode=="MULTIPLY" else y) for x,y in zip(a,b)][:3]
        return [*(map(sat,out) if cl else out),a[3]]
    raise ValueError(k)
def srgb8(u):
    v=u/255
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def compute(out,src,asset,inventory=None,require_eyes=True,route_b_groups=False,ocio=None,contract=None,verified_uv0=False,reference_target=None):
    ibytes=(src/"MaterialSidecar.json").read_bytes()
    doc=json.loads(ibytes)
    doc["route_b_groups"]=route_b_groups
    doc["reference_target"]=reference_target
    if contract is not None:
        ck(contract["source_sha256"]==doc["source_sha256"],"RNA contract/source mismatch")
        doc["verified_contract"]=contract
        doc["verified_uv0"]=verified_uv0
    if ocio is not None:
        coeff=ocio["coefficients"]
        ck(len(coeff)==3 and all(math.isfinite(x) and 0<x<1 for x in coeff) and abs(sum(coeff)-1)<1e-5,"bad luma coefficients")
        doc["verified_ocio_luma"]=coeff
    ck(doc.get("original_unchanged"),"source integrity declaration missing")
    source_path=Path(doc["source"]);ck(hashlib.sha256(source_path.read_bytes()).hexdigest()==doc["source_sha256"],"source changed")
    inv=json.loads((inventory or (src.parent/"109.json")).read_bytes())
    ck(inv["source_sha256"]==doc["source_sha256"],"visibility receipt mismatch")
    digest=hashlib.sha256(asset.read_bytes()).hexdigest();ck(digest==inv["glb"]["sha256"],"GLB hash mismatch")
    include=["// Blender material compatibility subset; texture arguments are already linear decoded.",
    "struct BioMatVal {float3 base;float alpha;float3 packedNormal;float normalStrength;};",
    "float4 BioGain(float4 p,float s){return float4(p.rgb*s,p.a);}",
    "float4 BioClear(float4 p){return float4(p.rgb,1.0);}",
    "float4 BioPremul(float4 p){return float4(p.rgb*p.a,1.0);}",
    "float4 BioClampRGB(float4 p){return float4(saturate(p.rgb),p.a);}",
    "float4 BioMix(float f,float4 a,float4 b,bool mulColor){return float4(lerp(a.rgb,mulColor?a.rgb*b.rgb:b.rgb,saturate(f)),a.a);}"]
    mats={};failed={}; images={}
    assigned={x["name"] for x in inv["glb"]["materials"]}
    fn_names={}
    for m in doc["materials"]:
        name=m["name"]
        if name not in assigned:continue
        ident=re.sub(r"[^a-zA-Z0-9_]","_",name)
        if ident!=name:ident+="_"+hashlib.sha256(name.encode()).hexdigest()[:10]
        ck(ident not in fn_names,"HLSL identifier collision")
        fn_names[ident]=name
        if isinstance(verified_uv0,list) and name not in verified_uv0:
            failed[name]="material lacks confirmed active UV0 binding in this diagnostic"
            continue
        try:
            q=Graph(m,doc).compile()
            q["hlsl_function"]=f"BioEval_{ident}"
            for t in q["texture_slots"]:
                if t["sha256"] not in images:
                    path=src/t["file"];ck(path.resolve().parent==src.resolve(),"unexpected packed path")
                    ck(hashlib.sha256(path.read_bytes()).hexdigest()==t["sha256"],"packed image binding hash changed")
                    images[t["sha256"]]=Image.open(path).convert("RGBA")
            incl=",".join(f"float4 t{i}" for i in range(len(q["texture_slots"])))
            include += [f"BioMatVal BioEval_{ident}({incl}) {{", f"    BioMatVal r; r.base=({H(q['base'])}).rgb;",
                 f"    r.alpha={H(q['alpha'])}; r.packedNormal=({H(q['normal'])}).rgb;",
                 f"    r.normalStrength={fmt(q['strength'])}; return r;","}"]
            pure=set();samples=[]
            for xy in [(x,y) for x in range(32) for y in range(32)]:
                ts=[]
                for t in q["texture_slots"]:
                    im=images[t["sha256"]];ix,iy=[min(d-1,int((k+.5)*d/32)) for k,d in zip(xy,im.size)]
                    px=im.getpixel((ix,iy));ts.append([*(srgb8(v) if t["colorspace"]=="sRGB" else v/255 for v in px[:3]),px[3]/255])
                c=E(q["base"],ts)[:3];a=E(q["alpha"],ts);normal=E(q["normal"],ts)[:3]
                ck(all(math.isfinite(x) for x in [*c,a,*normal]),"nonfinite evaluator result")
                pure.add(tuple(round(v*255) for v in c));samples.append((c,a,normal))
            q["cpu_test"]=dict(witness_samples=len(samples),distinct_rgb_rounded=len(pure),base_ranges=[[min(r[0][i] for r in samples),max(r[0][i] for r in samples)] for i in range(3)],
                alpha_range=[min(r[1] for r in samples),max(r[1] for r in samples)],encoded_normal_b_range=[min(r[2][2] for r in samples),max(r[2][2] for r in samples)],
                nonwhite_rgb_samples=sum(max(abs(x-1) for x in c)>1e-4 for c,_,_ in samples))
            mats[name]=q
        except (ValueError,TypeError,KeyError) as e:
            failed[name]=str(e)
    for name in assigned-mats.keys()-failed.keys():
        failed[name]="no exact authored material name in source sidecar"
    if require_eyes:
        ck(all(n in mats and mats[n]["cpu_test"]["nonwhite_rgb_samples"]>0 for n in ("l_eye","r_eye")),"eye proof not compiled")
    text="\n".join(include)+"\n"
    out.mkdir(parents=True,exist_ok=True)
    (out/"BiochaoMaterial.hlsli").write_text(text,encoding="utf-8",newline="\n")
    (out/"MaterialGraphReceipt.json").write_text(json.dumps(dict(profile=V_VERSION,
        scope="CPU evaluated material subgraph and independently executable HLSL functions; zero emission only; no BRDF, depth/blend override, bilinear filtering authority, tangent-space transform, complete UV binding or native visual claim.",
        source_sha256=doc["source_sha256"],sidecar_sha256=hashlib.sha256(ibytes).hexdigest(),glb_sha256=digest,hlsl_sha256=hashlib.sha256(text.encode()).hexdigest(),
        source_visibility={m["object"]:dict(hide_render=m["visibility"][0],hide_viewport=m["visibility"][1]) for m in inv["meshes"]},
        references=[URL+"/source/blender/gpu/shaders/material/gpu_shader_material_tex_image.glsl",
            URL+"/source/blender/nodes/shader/nodes/node_shader_mix_rgb.cc"],
        source_ocio=ocio,rna_contract_sha256=hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest() if contract else None,compiled=mats,unsupported=failed),indent=2)+"\n")
    print(json.dumps(dict(materials={k:v["cpu_test"] for k,v in mats.items()},unsupported=failed),indent=2))
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",type=Path,default=DEFAULT);ap.add_argument("--out",type=Path,default=RESULT)
    ap.add_argument("--glb",type=Path,default=DEFAULT.parent/"109.glb")
    ap.add_argument("--inventory",type=Path)
    a=ap.parse_args();compute(a.out,a.source,a.glb,a.inventory,not a.inventory)
