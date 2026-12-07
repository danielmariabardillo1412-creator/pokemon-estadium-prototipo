"""Read-only RNA supplement: capture facts absent in the preliminary sidecar."""
import hashlib, json, sys
from pathlib import Path
import bpy
out,expected=sys.argv[sys.argv.index("--")+1:][:2]
p=Path(bpy.data.filepath).resolve()
out=Path(out).resolve()
assert out.is_relative_to(Path(__file__).resolve().parent)
assert p.parent==Path("F:/cosas para pokemon estadium/modelos 151").resolve()
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
def sha(f):
    with open(f,"rb") as h:return hashlib.file_digest(h,"sha256").hexdigest()
assert sha(p)==expected
def sock(q):
    return dict(id=q.identifier,name=q.name,type=q.bl_idname,enabled=q.enabled)
def describe(t):
    if t is None:return None
    d=t.animation_data
    hooks=[d.action.name] if d and d.action else []
    nodes=[]
    keys=("vector_type","clamp_factor","clamp_result","use_clamp","factor_mode","blend_type","interpolation","extension","projection","space","uv_map","is_active_output","target")
    for n in t.nodes:
        vals={k:getattr(n,k) for k in keys if hasattr(n,k)}
        if n.type=="VALTORGB":
            c=n.color_ramp
            vals["ramp"]=dict(interpolation=c.interpolation,color_mode=c.color_mode,hue_interpolation=c.hue_interpolation,
                              points=[dict(position=x.position,rgba=list(x.color)) for x in c.elements])
        nodes.append(dict(name=n.name,type=n.bl_idname,key=vals,inputs=[sock(q) for q in n.inputs],
                          outputs=[sock(q) for q in n.outputs]))
    return dict(nodes=nodes,action=hooks,driver_count=len(d.drivers) if d else 0,nla_tracks=len(d.nla_tracks) if d else 0)
graph={m.name:dict(surface_method=m.surface_render_method,alpha_overlap=m.use_transparency_overlap,
                    graph=describe(m.node_tree)) for m in bpy.data.materials if m.node_tree}
groups={g.name:describe(g) for g in bpy.data.node_groups if g.bl_idname=="ShaderNodeTree"}
objects=[dict(object=o.name,active_render_uv=[u.name for u in o.data.uv_layers if u.active_render],
              hide_render=o.hide_render,collections=[c.name for c in o.users_collection]) for o in bpy.data.objects if o.type=="MESH"]
def uvhash(uv):
    layer=next((x for x in uv.data.uv_layers if x.active_render),None)
    if layer is None or len(uv.data.uv_layers)!=1:return None
    coords={tuple(round(float(v),4) for v in (u.uv.x,1-u.uv.y)) for u in layer.data}
    coords=sorted(tuple(0.0 if v==0 else v for v in a) for a in coords)
    return dict(count=len(coords),sha=hashlib.sha256(json.dumps(coords).encode()).hexdigest())
def primitive_witness(obj,world=False):
    m=obj.data
    layer=next((x for x in m.uv_layers if x.active_render),None)
    if layer is None:return None
    m.calc_loop_triangles()
    rows={}
    positions=[obj.matrix_world@v.co if world else v.co for v in m.vertices]
    for t in m.loop_triangles:
        mat=obj.material_slots[t.material_index].material
        if mat is None:return None
        # Same Blender object-local basis conversion as glTF export.
        key=tuple(sorted(tuple(round(float(x),4) or 0.0 for x in
                              (positions[m.loops[l].vertex_index].x,
                               positions[m.loops[l].vertex_index].z,
                               -positions[m.loops[l].vertex_index].y,
                               layer.data[l].uv.x,1-layer.data[l].uv.y))
                         for l in t.loops))
        rows.setdefault(mat.name,[]).append(key)
    return dict(active_layer=layer.name,materials={n:dict(count=len(keys),
        sha=hashlib.sha256(json.dumps(sorted(keys)).encode()).hexdigest()) for n,keys in rows.items()})
if "--primitive-witness" in sys.argv:
    for o in objects:o["primitive_witness"]=primitive_witness(bpy.data.objects[o["object"]])
if "--world-witness" in sys.argv:
    for o in objects:o["primitive_witness"]=primitive_witness(bpy.data.objects[o["object"]],True)
if "--uv-witness" in sys.argv:
    for o in objects:o["uv_witness"]=uvhash(bpy.data.objects[o["object"]])
assert sha(p)==expected
out.parent.mkdir(parents=True,exist_ok=True)
def outputs(tree):
    return dict(outputs=[dict(name=n.name,target=n.target,active=n.is_active_output,
                  links={s.identifier:[[l.from_node.name,l.from_socket.identifier,l.from_socket.name]
                                      for l in s.links] for s in n.inputs if s.is_linked})
                 for n in tree.nodes if n.type=="OUTPUT_MATERIAL"],
                selected={key:getattr(tree.get_output_node(key),"name",None)
                          for key in ("ALL","EEVEE","CYCLES")})
output_contract=dict(schema="blender-rna-output-v1",blender_version=list(bpy.app.version),
    source_sha256=expected,materials={m.name:outputs(m.node_tree) for m in bpy.data.materials if m.node_tree},
    groups={g.name:{n.name:n.is_active_output for n in g.nodes if n.type=="GROUP_OUTPUT"}
            for g in bpy.data.node_groups if g.bl_idname=="ShaderNodeTree"})
out.write_text(json.dumps(dict(source_sha256=expected,materials=graph,groups=groups,objects=objects,output_contract=output_contract),indent=2,ensure_ascii=False),encoding="utf-8")
