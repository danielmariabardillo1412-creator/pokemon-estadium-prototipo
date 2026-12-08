"""Read-only coordinate-matched Blender rays and source material metadata."""
import bpy,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import barycentric_transform
d=int(sys.argv[sys.argv.index("--")+1])
C=Path(__file__).parent
k=f"{d:03}"
p=C.parent/"Stadium03C-0004"/f"RefPlan-{k}.json"
plan=json.loads(p.read_bytes())
digest=lambda p: hashlib.file_digest(open(p,"rb"),"sha256").hexdigest()
original=Path(bpy.data.filepath)
assert original==Path(plan["source"]) and digest(original)==plan["source_sha256"]
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
vi={10:3,11:2}[d]
cam=plan["views"][vi]
world=lambda a:Vector((a[0],-a[2],a[1]))
pos=world(cam["eye"]); basis=world(cam["look"]).to_track_quat("-Z","Y")
for obj in bpy.context.scene.objects:
 if obj.type=="ARMATURE":obj.data.pose_position="REST"
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
objects={}
for name,visible in plan["visibility"].items():
 if visible:
  ob=bpy.data.objects[name].evaluated_get(dg)
  ob.data.calc_loop_triangles()
  objects[name]=ob
def default(s):
 a=getattr(s,"default_value",None)
 if a is None or isinstance(a,(int,float,str,bool)):return a
 try:return [float(x) for x in a]
 except (TypeError,ValueError):return None
sourcegraphs={}
def graph(mat):
 tree=mat.node_tree
 nodes=[]
 for n in tree.nodes:
  row=dict(name=n.name,type=n.type,inputs=[(s.name,s.identifier,default(s)) for s in n.inputs if not s.is_linked])
  for f in ("operation","blend_type","interpolation","extension","uv_map","vector_type","projection"):
   if hasattr(n,f):row[f]=getattr(n,f)
  if n.type=="TEX_IMAGE" and n.image:
   im=n.image
   packed=im.packed_file
   if packed:
    raw=bytes(packed.data)
   else:
    path=Path(bpy.path.abspath(im.filepath))
    raw=path.read_bytes() if path.is_file() else None
   row["image"]=dict(name=im.name,dimensions=list(im.size),channels=im.channels,space=im.colorspace_settings.name,alpha=im.alpha_mode)
   if raw:
    h=hashlib.sha256(raw).hexdigest()
    f=C/"Private-Blender-Images"/(h+".img")
    f.parent.mkdir(exist_ok=True)
    if not f.exists():f.write_bytes(raw)
    row["image"]["source_encoded_sha256"]=h
  nodes.append(row)
 return dict(nodes=nodes,links=[[x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier] for x in tree.links])
rows=[]
for q in json.loads((C/"Points.json").read_bytes())[k]:
 x,y,i=q["x"],q["y"],q["sample"];ox,oy=plan["offsets"][i]
 xy=(x+.5+ox,y+.5+oy); t=math.tan(math.radians(42)*.5)
 direction=basis@Vector(((xy[0]/900*2-1)*t*900/650,(1-xy[1]/650*2)*t,-1)).normalized()
 hits=[]
 for name,ob in objects.items():
  inv=ob.matrix_world.inverted()
  ok,pt,normal,face=ob.ray_cast(inv@pos,(inv.to_3x3()@direction).normalized())
  if not ok:continue
  mesh=ob.data
  mat=ob.material_slots[mesh.polygons[face].material_index].material
  for tri in mesh.loop_triangles:
   if tri.polygon_index!=face:continue
   coords=[mesh.vertices[v].co for v in tri.vertices]
   bary=barycentric_transform(pt,*coords,Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
   if min(bary)<-1e-5:continue
   names={}
   for uv in mesh.uv_layers:
    a=[uv.data[v].uv for v in tri.loops]
    names[uv.name]=[list(sum((t*q for t,q in zip(a,bary)), Vector((0,0)))),[list(t) for t in a]]
   if mat.name not in sourcegraphs:sourcegraphs[mat.name]=graph(mat)
   wp=ob.matrix_world@pt
   hits.append(dict(distance=(wp-pos).length,object=name,face=face,triangle=int(tri.index),loops=list(tri.loops),vertices=list(tri.vertices),corner_positions_source=[list(ob.matrix_world@a) for a in coords],local_normal=list(normal),barycentric=list(bary),uv_sets=names,material=mat.name))
 hits.sort(key=lambda hit:hit["distance"])
 rows.append(dict(x=x,y=y,sample=i,physical_xy=xy,hit=hits[0] if hits else None))
assert digest(original)==plan["source_sha256"]
(C/f"Blender-Point-{k}.json").write_text(json.dumps(dict(dex=d,source_sha=plan["source_sha256"],camera=cam,view_size=[900,650],samples=rows,graphs=sourcegraphs),indent=2))
