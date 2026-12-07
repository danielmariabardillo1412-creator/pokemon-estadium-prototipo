"""Build an isolated editor DLL from the unchanged, verified GasSorted010 baseline."""
import hashlib, json, os, re, subprocess
from pathlib import Path
from PIL import Image
D=Path(__file__).parent.resolve()
LAB=Path("F:/StadionLab")
ED=LAB/"StadiumHD_005A_EditorLive_004"
OLD=ED/"GasSorted010"
HD=LAB/"StadiumHD_Renderer_004/hd004"
GAS=ED/"renderer/AnimatedPreview"
FA=ED/"FaceAnimation_006"
A=LAB/"StadiumHD_Biochao_Audit"
SRC=A/"Source"
OUT=A/"DX11_MaterialRoute"
ART=SRC/"KoffingMaps"
T=LAB/"msys64/clang64/bin"
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):return sha_bytes(p.read_bytes())
def run(metadata, shader, visualize, *, source_receipt=None, maps=None, output=None, experimental_transform=None):
    OUT=output or globals()['OUT']
    ART=maps or globals()['ART']
    OUT.mkdir(exist_ok=True)
    (OUT/"raw").mkdir(exist_ok=True)
    source=json.loads((source_receipt or SRC/"109.json").read_bytes())
    original=Path(source["glb_path"])
    digest=sha(original)
    if digest!=source["glb"]["sha256"]:raise ValueError("unverified GLB")
    side=ART/"MaterialSidecar.json"
    material_doc=json.loads(side.read_bytes())
    if material_doc["source_sha256"]!=source["source_sha256"]:raise ValueError("sidecar/source mismatch")
    binds=json.loads(metadata.read_bytes())
    if not binds:raise ValueError("no available graph cases")
    names=[m["name"] for m in source["glb"]["materials"]]
    declarations=[]
    opening={}
    for i,m in enumerate(binds,1):
        name=m["name"]
        if names.count(name)!=1 or len(m["textures"])>8 or name in opening:raise ValueError(name)
        opening[name]=i
        declarations.append('case '+str(i)+': {')
        for s,t in enumerate(m["textures"]):
            pin=t["sha256"]
            if not re.fullmatch(r"[a-f0-9]{64}",pin):raise ValueError("bad SHA")
            img=ART/(pin+".png")
            if sha(img)!=pin:raise ValueError("bad source map SHA")
            with Image.open(img) as im:
                w,h=im.size
                if max(w,h)>8192:raise ValueError("unsupported source map size")
                b=im.convert("RGBA").tobytes()
            rd=sha_bytes(b)
            (OUT/"raw"/(rd+".rgba")).write_bytes(b)
            interp={"Linear":0,"Closest":1}[t["interpolation"]]
            wrap={"REPEAT":0,"EXTEND":1,"CLIP":2,"MIRROR":3}[t["extension"]]
            color={"sRGB":1,"Non-Color":0,"Linear Rec.709":0}[t["color_space"]]
            declarations.append(f'BioMap({s},"{rd}",{w},{h},{color},{interp},{wrap});')
        declarations.append('break; }')
    hlsl=shader.read_text(encoding="utf-8-sig")
    ps=visualize.read_text(encoding="utf-8-sig")
    rawdelimiter="BIOCHAO_HLSL"
    if (")"+rawdelimiter+'"') in hlsl+ps:raise ValueError("bad include")
    (OUT/"bio_shader.hpp").write_text('R"'+rawdelimiter+"("+hlsl+"\n"+ps+")"+rawdelimiter+'"\n',encoding="utf-8")
    (OUT/"bio_maps.hpp").write_text("\n".join(declarations)+"\n",encoding="utf-8")
    src=OLD/"native_gas_sorted010.cpp"
    pin=json.loads((OLD/"BuildReceipt.json").read_bytes())["source"]
    if sha(src)!=pin:raise ValueError("base DLL source changed")
    s=src.read_text(encoding="utf-8-sig")
    def one(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError(f"{s.count(a)} anchors for {a}")
        s=s.replace(a,b)
    one("    SourceOccurrence sourceOccurrence{};", """    SourceOccurrence sourceOccurrence{};
    std::array<ComPtr<ID3D11ShaderResourceView>,8> bioSRV;
    std::array<ComPtr<ID3D11SamplerState>,8> bioSampler;""")
    one('R"(\nfloat4 PS(Out o,bool front:SV_IsFrontFace):SV_Target {',
        '#include "bio_shader.hpp"\nR"(\nfloat4 PS(Out o,bool front:SV_IsFrontFace):SV_Target {\n'
        ' if(auxPad1>0u) return BiochaoProbe(o,front);')
    materialmap="".join(f'if(m.name=="{name}") g.args.auxPad1={ix}u;\n' for name,ix in opening.items())
    hidden={o["object"] for o in source["meshes"] if o["visibility"][0]}
    data=original.read_bytes()
    gj=json.loads(data[20:20+int.from_bytes(data[12:16],"little")])
    nodes=[i for i,n in enumerate(gj["nodes"]) if n.get("name") in hidden and "mesh" in n]
    if len(nodes)!=len(hidden) and not source.get("verified_omitted_render_hidden"):raise ValueError("unverified visibility mapping")
    hide="||".join(f"p.sourceOccurrence.node=={i}u" for i in nodes) or "false"
    # The generated functions use the same eight shader slots already captured/restored by the renderer.
    byname={m["name"]:m for m in material_doc["materials"]}
    a2c="||".join(f"g.args.auxPad1=={i}u" for name,i in opening.items() if byname[name]["render_method"]=="DITHERED") or "false"
    one('            Check(d->CreateBlendState(&st.blend,g.blend.GetAddressOf()),"blend");',
        (D/"map_bind.inc").read_text().replace("BIND_MAP_SELECT",materialmap).replace("EXACT_GEOMETRY_SHA",digest).replace("DITHERED_MATERIALS",a2c)+
        '            Check(d->CreateBlendState(&st.blend,g.blend.GetAddressOf()),"blend");')
    one('            const auto part=p.sourceOccurrence.material;',f'''            if(const auto x=std::getenv("PORT_HD_BIOCHAO_VISIBILITY");
                x&&std::string_view(x)=="offline"&&joinedGlbSha=="{digest}"&&({hide}))return;
            const auto part=p.sourceOccurrence.material;''')
    one('            c->PSSetShaderResources(0,8,tex);c->PSSetSamplers(0,8,sam);',
        '''            if(gpu.auxPad1)for(unsigned k=0;k<8;++k){tex[k]=p.bioSRV[k].Get();sam[k]=p.bioSampler[k].Get();}
            c->PSSetShaderResources(0,8,tex);c->PSSetSamplers(0,8,sam);''')
    one("        const auto pose=anim::Pose(scene.source,defaultScene,",
        '        const bool auditBind=std::getenv("PORT_HD_ROUTE_B_BIND_WITNESS")!=nullptr;\n'
        "        const auto pose=anim::Pose(scene.source,defaultScene,")
    one("            scene.source.animations.empty()?std::nullopt:std::optional<size_t>(clipIndex),updating?first:time);",
        "            auditBind||scene.source.animations.empty()?std::nullopt:std::optional<size_t>(clipIndex),updating?first:time);")
    one("        if(!definition||last<=first)return true;",
        '        if(std::getenv("PORT_HD_ROUTE_B_BIND_WITNESS")||!definition||last<=first)return true;')
    if experimental_transform:s=experimental_transform(s)
    outsrc=OUT/"native_biochao_b.cpp";outsrc.write_text(s,encoding="utf-8")
    cache=LAB/"StadiumHD_004_build/fastgltf"; R=HD/"Renderer"; S=HD/"Audit004_CommonLighting/USUM/SmokeDx11"
    dll=OUT/"lib_biochao_b.dll"
    gaspy=next((HD/"Continuidad").glob("**/GasSorted010/build_sorted.py")).parent
    args=[str(T/"clang++.exe"),"-std=gnu++20","-O1","-DNDEBUG","-shared","-DFASTGLTF_USE_64BIT_FLOAT=0",
      "-DHD004_EXPLICIT_ROLE_CONTRACT=1","-DHD005_MATERIAL_MOTION_PROBE=1","-DHD005_GAS_DEPTH_OBSERVE=1",
      *["-I"+str(x) for x in (D,OUT,OLD,gaspy,ED/"GasShared009",gaspy.parent/"GasShared009",ED/"GasVisual008",FA,ED/"EyeAblation",ED/"FaceDiagnosis_005",ED/"FacePreview",ED/"GasParticleProof_005",GAS,
                              LAB/"StadiumHD_005A_EditorLive_002/GasOpacity",ED/"renderer",LAB/"StadiumHD_005A_EditorLive_003/renderer",
                              LAB/"StadiumHD_005A_GasHostJoin_001",R,R/"fastgltf/include",S,S/"NativeDraw",S/"NativeDraw/ShaderBridge")],
      str(outsrc),*[str(cache/n) for n in ("libfastgltf.a","libfastgltf_simdjson.a","libfastgltf_simdutf.a")],
      "-ld3d11","-ld3dcompiler","-lwindowscodecs","-lole32","-luuid","-lbcrypt","-ldxguid","-o",str(dll)]
    subprocess.run(args,env=dict(os.environ,PATH=str(T)+os.pathsep+os.environ.get("PATH","")),check=True)
    (OUT/"RouteB_Build.json").write_text(json.dumps(dict(dll=str(dll),dll_sha=sha(dll),render_source_sha=sha(outsrc),geometry_sha=digest,
      materials=opening,sidecar_sha=sha(side),generated_shader_sha=sha(shader),texture_contract_sha=sha(metadata),hidden_nodes=nodes),indent=2)+"\n")
if __name__=="__main__":
    import sys
    run(*[Path(a) for a in sys.argv[1:]])
