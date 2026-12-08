"""Original Blender point rays, no Cycles jitter and no save."""
import bpy,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import barycentric_transform
d=int(sys.argv[sys.argv.index("--")+1])
o=Path(__file__).parent
k=f"{d:03}"
p=o.parent/"Stadium03C-0004"/f"RefPlan-{k}.json"
plan=json.loads(p.read_bytes())
digest=lambda p: hashlib.file_digest(open(p,"rb"),"sha256").hexdigest()
original=Path(bpy.data.filepath)
assert original==Path(plan["source"]) and digest(original)==plan["source_sha256"]
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
x,y,vi={10:(430,396,3),11:(322,288,2)}[d]
cam=plan["views"][vi]
world=lambda a:Vector((a[0],-a[2],a[1]))
pos=world(cam["eye"]); basis=world(cam["look"]).to_track_quat("-Z","Y")
for obj in bpy.context.scene.objects:
 if obj.type=="ARMATURE":obj.data.pose_position="REST"
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
rows=[]
for i,(ox,oy) in enumerate(plan["offsets"]):
 xy=(x+.5+ox,y+.5+oy); t=math.tan(math.radians(42)*.5)
 direction=basis@Vector(((xy[0]/900*2-1)*t*900/650,(1-xy[1]/650*2)*t,-1)).normalized()
 hits=[]
 for name,visible in plan["visibility"].items():
  if not visible:continue
  ob=bpy.data.objects[name].evaluated_get(dg)
  inv=ob.matrix_world.inverted()
  ok,pt,normal,face=ob.ray_cast(inv@pos,(inv.to_3x3()@direction).normalized())
  if not ok:continue
  mesh=ob.data
  index=mesh.polygons[face].material_index
  mat=ob.material_slots[index].material
  mesh.calc_loop_triangles()
  for tri in mesh.loop_triangles:
   if tri.polygon_index!=face:continue
   coords=[mesh.vertices[v].co for v in tri.vertices]
   bary=barycentric_transform(pt,*coords,Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
   if min(bary)<-1e-5:continue
   names={}
   for uv in mesh.uv_layers:
    a=[uv.data[v].uv for v in tri.loops]
    names[uv.name]=[list(sum((t*q for t,q in zip(a,bary)), Vector((0,0)))),[list(t) for t in a]]
   nodes=[]
   if mat and mat.use_nodes:
    for n in mat.node_tree.nodes:
     if n.type=="TEX_IMAGE" and n.image:
      nodes.append(dict(name=n.name,image=n.image.name,interpolation=n.interpolation,space=n.image.colorspace_settings.name,extend=n.extension))
   wp=ob.matrix_world@pt
   hits.append(dict(distance=(wp-pos).length,object=name,face=face,loops=list(tri.loops),vertices=list(tri.vertices),corner_positions_source=[list(ob.matrix_world@a) for a in coords],local_normal=list(normal),barycentric=list(bary),uv_sets=names,material=mat.name,images=nodes))
 hits.sort(key=lambda hit:hit["distance"])
 rows.append(dict(sample=i,physical_xy=xy,hit=hits[0] if hits else None))
assert digest(original)==plan["source_sha256"]
(o/f"Blender-Point-{k}.json").write_text(json.dumps(dict(dex=d,source_sha=plan["source_sha256"],camera=cam,view_size=[900,650],samples=rows),indent=2))
