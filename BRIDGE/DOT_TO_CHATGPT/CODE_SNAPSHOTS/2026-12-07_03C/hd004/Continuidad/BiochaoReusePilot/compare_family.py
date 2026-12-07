"""Repeatable DX11 A/B from a pinned, per-actor Blender companion."""
import argparse,csv,json,os,re,subprocess,sys,time
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
D=Path(__file__).parent.resolve()
sys.path.insert(0,str(D.parent/"BiochaoSidecarDX11"))
sys.path.insert(0,str(D.parent/"BiochaoDX11"))
sys.path.insert(0,str(D.parent/"BiochaoMaterialGraph"))
from uv_program import hlsl as uv_hlsl
from build_route_b import run as build, sha, OLD
from compare_koffing import v
from compare_catalog import BUILD
def run(args):
    sr=json.loads(args.source_receipt.read_bytes())
    original=Path(sr["glb_path"])
    if sha(original)!=sr["glb"]["sha256"]:raise ValueError("unverified asset")
    g=json.loads(args.graph_receipt.read_bytes())
    # The Khronos viewport variant is independently pinned to the same original
    # source but has different geometry bytes and fewer visible material slots.
    if g["source_sha256"]!=sr["source_sha256"] or sha(args.shader)!=g["hlsl_sha256"] or sha(args.maps/"MaterialSidecar.json")!=g["sidecar_sha256"]:
        raise ValueError("unverified graph/shader/source join")
    if not sr.get("verified_omitted_render_hidden") and g["glb_sha256"]!=sr["glb"]["sha256"]:
        raise ValueError("unverified material receipt / geometry join")
    dex=int(sr["dex"]); out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    masks=g["compiled"]
    names={m["name"] for m in sr["glb"]["materials"]}
    approved=set(masks)&names
    if not approved:raise ValueError("no exact material identity matches")
    if args.require_complete and approved!=names:raise ValueError(f"unhandled: {sorted(names-approved)}")
    binds=[]
    operations=[]
    for i,name in enumerate(sorted(approved),1):
        m=masks[name]
        f=m.get("hlsl_function","BioEval_"+name)
        if not re.fullmatch(r"[a-zA-Z_]\w*",f):raise ValueError("invalid HLSL symbol")
        slots=[dict(sha256=x["sha256"],color_space=x["colorspace"],interpolation=x["filter"],extension=x["address"])
            for x in m["texture_slots"]]
        texnames=[("baseTex","baseSampler"),("emTex","emSampler"),("mrTex","mrSam"),("nTex","nSam"),
                  ("aoTex","aoSam"),("coatTex","coatSam"),("coatRTex","coatRSam"),("coatNTex","coatNSam")]
        def sample(n,s,x):
            if "uv_program" in x:return f"{n}.Sample({s},{uv_hlsl(x['uv_program'])})"
            rows=x.get("uv_affine")
            if not rows:return f"{n}.Sample({s},o.uv0)"
            q=x["uv_post"]
            if q["operation"]!="PINGPONG" or q["axis"]!="U":raise ValueError("unverified UV operation")
            mat=[format(float(v),".12g") for v in rows]
            a,b=",".join(mat[:3]),",".join(mat[3:])
            length=format(float(q["length"]),".12g")
            return f"{n}.Sample({s},BioRouteUV(o.uv0,float3({a}),float3({b}),{length}))"
        t=",".join(sample(n,s,x) for (n,s),x in zip(texnames,m["texture_slots"],strict=False))
        operations.append(f"case {i}u: m={f}({t}); break;")
        binds.append(dict(name=name,textures=slots))
    meta=out/"TextureBindings.json"
    meta.write_text(json.dumps(binds,indent=2)+"\n")
    viz=out/"Probe.hlsl"
    viz.write_text("float BioPing(float x,float p){return p-abs(frac(x/(2*p))*2*p-p);}\nfloat2 BioRouteUV(float2 uv,float3 u,float3 v,float p){float3 h=float3(uv,1.0); float x=dot(h,u);return float2(abs(frac((x-p)/(2*p))*2*p-p),dot(h,v));}\nfloat4 BiochaoProbe(Out o,bool front){BioMatVal m=(BioMatVal)0;switch(auxPad1){"
        +"".join(operations)+"default:return float4(1,0,1,1);}"
        +"if(mode==1 && m.alpha<uvA.w) discard;"
        +"return float4(encode!=0?ToSrgb(m.base):m.base,m.alpha);}\n")
    build(meta,args.shader,viz,source_receipt=args.source_receipt,maps=args.maps,output=out)
    if args.build_only:return
    dll=out/"lib_biochao_b.dll"
    host=args.host or BUILD/"StadiumHDSceneCatalog.exe"
    # Rotate through a named preview clip, not a binding for the battle runtime.
    matches=[]
    for token in ("battlewait01_loop","defaultwait01_loop","_ba10_waitA01"):
        matches=[i for i,m in enumerate(sr["glb"]["animations"]) if token in m["name"]]
        if len(matches)==1:break
    if len(matches)!=1 and not args.bind_pose:raise ValueError("no uniquely verified preview loop; no visual acceptance")
    role=[matches[0]] if len(matches)==1 and not args.bind_pose else []
    clips={i:dict(index=j,ticks=v.clip_ticks(v.get_doc(original),j)) for i,j in enumerate(role)}
    def capture(tag,probe):
        loc=out/tag
        env=v.stage(loc,[dict(dex=dex,path=str(original),sha256=sha(original),clip=clips)])
        env.pop("PORT_HD_IRIS_AUDIT",None)
        if args.bind_pose:env["PORT_HD_ROUTE_B_BIND_WITNESS"]="1"
        if probe:
            env["PORT_HD_BIOCHAO_MAPS"]=str(out/"raw");env["PORT_HD_BIOCHAO_VISIBILITY"]="offline"
        shots=[(f"{i}_{f}",yaw,f) for i,yaw in enumerate((0,47,135,180)) for f in ([0,32768,58982] if clips else [0])]
        (loc/"shared.plan").write_text("".join(f"{name} {dex} 0 0 0 0 0 {angle} 0 {frame} 0 0\n" for name,angle,frame in shots),encoding="ascii")
        t=time.monotonic()
        with (loc/"scene.log").open("xb") as log:
            proc=subprocess.Popen([str(host),str(loc),str(dll),"hidden"],env=env,cwd=loc,stdout=log,stderr=subprocess.STDOUT,
              creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            try: rc=proc.wait(timeout=75)
            finally:
                if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
        frames=list(csv.DictReader((loc/"frames.tsv").open(),delimiter="\t")) if (loc/"frames.tsv").exists() else []
        blank=[f["label"] for f in frames if int(f["foreground"])<=200]
        if rc or len(frames)!=len(shots) or (blank and not args.allow_blank_diagnostic) or len(blank)==len(shots):raise RuntimeError(f"incomplete {tag}: {rc}; blank={blank}")
        for z,_,_ in shots:
            with Image.open(loc/(z+".ppm")) as im:im.save(loc/(z+".png"))
        return dict(tag=tag,pid=proc.pid,seconds=time.monotonic()-t,empty_views=blank,frames=frames)
    a=capture("A",False);b=capture("B",True)
    card=Image.new("RGB",(900,690),(19,23,31));pen=ImageDraw.Draw(card)
    pen.text((10,7),f"{dex:03}  A: GLB portador sin sidecar",fill="white")
    pen.text((460,7),f"B: grafo Blender + visibilidad",fill="white")
    delta={}
    for i,row in enumerate(a["frames"]):
        z=row["label"]
        with Image.open(out/"A"/(z+".png")) as ia, Image.open(out/"B"/(z+".png")) as ib:
            q=ImageChops.difference(ia,ib)
            delta[z]=sum(max(px)>2 for px in q.get_flattened_data())
            if i in (0, len(a["frames"])//2):
                y=27 if i==0 else 353
                card.paste(ia.resize((450,325)),(0,y));card.paste(ib.resize((450,325)),(450,y))
    card.save(out/"Comparacion_AB.png")
    (out/"DX11Receipt.json").write_text(json.dumps(dict(dex=dex,scope="base color, alpha and render visibility, existing DX11; not lighting or complete parity",
       geometry_sha=sha(original),visible_graph_programs=sorted(approved),unsupported_materials=sorted(names-approved),
       clip_indices=role,max_changed=max(delta.values()),delta=delta,original_unchanged=sr["original_unchanged"],A=a,B=b),
       ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"{dex}: {len(a['frames'])+len(b['frames'])} DX11 captures; {len(approved)}/{len(names)} graphs; changed up to {max(delta.values())} px")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("source_receipt","graph_receipt","shader","maps","out"):p.add_argument(arg,type=Path)
    p.add_argument("--require-complete",action="store_true")
    p.add_argument("--build-only",action="store_true")
    p.add_argument("--allow-blank-diagnostic",action="store_true")
    p.add_argument("--bind-pose",action="store_true")
    p.add_argument("--host",type=Path)
    run(p.parse_args())
