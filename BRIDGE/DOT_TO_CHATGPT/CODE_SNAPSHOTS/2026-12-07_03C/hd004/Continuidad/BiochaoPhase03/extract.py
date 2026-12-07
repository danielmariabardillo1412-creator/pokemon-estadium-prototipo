from pathlib import Path
import sys, json, os, hashlib
import bpy
args=sys.argv[sys.argv.index("--")+1:]
dex,out=int(args[0]),Path(args[1]).resolve()
source=Path(bpy.data.filepath).resolve()
home=Path("F:/StadionLab/StadiumHD_Biochao_Audit/Phase03").resolve()
assert out.parents[1]==home/"Models" and out.parent.name==f"{dex:03}"
assert source.parent==Path("F:/cosas para pokemon estadium/modelos 151").resolve()
assert source.stem.lower() in (f"pm{dex:04}",f"pm{dex:04}_00") and 1<=dex<=151 and dex!=109
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
original=sha(source)
assert original==args[2], "source changed before Blender"
here=Path(__file__).resolve().parent
# Reuse the established graph/node extraction, preserving socket identifiers.
helper=here.parent/"BiochaoMaterialGraph/extract_sample.py"
code=helper.read_text(encoding="utf-8-sig")
start=code.index("def val(")
end=code.index("images={}",start)
exec(compile(code[start:end],str(helper),"exec"))
def tree(t):
    return dict(nodes=[dict(params(n),group=getattr(getattr(n,"node_tree",None),"name",None),
        uv_map=getattr(n,"uv_map",None)) for n in t.nodes], links=[dict(
        source=[l.from_node.name,l.from_socket.identifier,l.from_socket.name],
        target=[l.to_node.name,l.to_socket.identifier,l.to_socket.name]) for l in t.links])
images={}
missing=[]
for im in bpy.data.images:
    if im.packed_file:
        payload=bytes(im.packed_file.data)
        reason="packed"
    elif im.source=="FILE" and im.filepath_raw:
        path=Path(bpy.path.abspath(im.filepath_raw)).resolve()
        if not path.is_relative_to(source.parent):
            missing.append(dict(image=im.name,reason="reference outside collection"));continue
        if not path.is_file():
            missing.append(dict(image=im.name,reason="missing original"));continue
        payload=path.read_bytes()
        reason="associated local"
    else:
        if im.source not in ("VIEWER",) and im.name not in ("Render Result",):
            missing.append(dict(image=im.name,reason=f"unresolved {im.source}"))
        continue
    h=hashlib.sha256(payload).hexdigest()
    ext=".png" if payload.startswith(b"\x89PNG\r\n\x1a\n") else ".jpg" if payload.startswith(b"\xff\xd8\xff") else ".source"
    file=out/(h+ext)
    if not file.exists():file.write_bytes(payload)
    images[im.name]=dict(sha256=h,file=file.name,size=list(im.size),channels=im.channels,
        colorspace=im.colorspace_settings.name,alpha=im.alpha_mode,provenance=reason,
        packed_file_count=len(im.packed_files))
mats=[dict(name=m.name,render_method=m.surface_render_method,cull=m.use_backface_culling,
    **tree(m.node_tree)) for m in bpy.data.materials if m.node_tree]
groups={t.name:tree(t) for t in bpy.data.node_groups if t.bl_idname=="ShaderNodeTree"}
assert sha(source)==original
side=dict(source_sha256=original,original_unchanged=True,source=str(source),
          images=images,unresolved_images=missing,materials=mats,groups=groups,
          collections=[dict(name=c.name,hide_render=c.hide_render,hide_viewport=c.hide_viewport,
                    objects=[o.name for o in c.objects],children=[o.name for o in c.children]) for c in bpy.data.collections])
(out/"MaterialSidecar.json").write_text(json.dumps(side,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sys.argv=[*sys.argv[:sys.argv.index("--")+1],str(dex),str(out/"Asset.json"),"export"]
inv=here.parent/"BiochaoAudit/blend_inventory.py"
exec(compile(inv.read_text(encoding="utf-8-sig"),str(inv),"exec"),{"__file__":str(inv)})


