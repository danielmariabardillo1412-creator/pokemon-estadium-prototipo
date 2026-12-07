"""Read-only UV and bounds matrix. Separate channel transport from geometry changes."""
import hashlib,json,sys
from pathlib import Path
import bpy
args=sys.argv[sys.argv.index("--")+1:]
out=Path(args[0]).resolve()
source=Path(bpy.data.filepath).resolve()
base=Path("F:/StadionLab/StadiumHD_Biochao_Audit/Phase03C").resolve()
assert out.is_relative_to(base) and source.parent==Path("F:/cosas para pokemon estadium/modelos 151").resolve()
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
original=sha(source)
assert original==args[1] and not bpy.context.preferences.filepaths.use_scripts_auto_execute
deps=bpy.context.evaluated_depsgraph_get()
rows={}
for o in bpy.data.objects:
    if o.type!="MESH":continue
    modalities={}
    evaluated=o.evaluated_get(deps)
    for label,mesh,world in (("original",o.data,o.matrix_world),("evaluated",evaluated.data,evaluated.matrix_world)):
        mesh.calc_loop_triangles()
        triangles=[[mesh.loops[l].vertex_index for l in t.loops] for t in mesh.loop_triangles]
        vertices=[list(v.co) for v in mesh.vertices]
        points=[list(world@v.co) for v in mesh.vertices]
        layers={}
        for uv in mesh.uv_layers:
            layers[uv.name]=dict(active_render=uv.active_render,active_edit=(mesh.uv_layers.active==uv),
                coordinates=[list(x.uv) for x in uv.data],
                triangle_loops=[list(t.loops) for t in mesh.loop_triangles])
        modalities[label]=dict(vertices=vertices,world=points,layers=layers,triangles=triangles,
            materials=[mesh.materials[t.material_index].name if t.material_index<len(mesh.materials) and mesh.materials[t.material_index] else None for t in mesh.loop_triangles])
    rows[o.name]=modalities
assert sha(source)==original
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(dict(source_sha=original,objects=rows),separators=(",",":")),encoding="utf-8")
