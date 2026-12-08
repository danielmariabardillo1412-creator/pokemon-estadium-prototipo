"""Read-only Blender enumeration of all surfaces near the two focal rays."""
import bpy,sys,math,json,hashlib,itertools
from pathlib import Path
from mathutils import Vector
C=Path(__file__).parent
P=C.parent.parent
k=sys.argv[sys.argv.index("--")+1]
assert k in ("010","011")
plan=json.loads((P/"Stadium03C-0004"/f"RefPlan-{k}.json").read_bytes())
src=Path(bpy.data.filepath)
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert src==Path(plan["source"]) and digest(src)==plan["source_sha256"]
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
data=json.loads((C/"A-Coverage.json").read_bytes())[k]
private=json.loads((C/"A-Private-Coordinates.json").read_bytes())[k]
qy,qx=data["physical_xy"][1],data["physical_xy"][0]
cam=plan["views"][3 if k=="010" else 2]
world=lambda a:Vector((a[0],-a[2],a[1]))
pos=world(cam["eye"]); basis=world(cam["look"]).to_track_quat("-Z","Y")
tan=math.tan(math.radians(42)*.5)
r=basis@Vector(((qx/900*2-1)*tan*900/650,(1-qy/650*2)*tan,-1)).normalized()
for o in bpy.context.scene.objects:
 if o.type=="ARMATURE":o.data.pose_position="REST"
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
rows=[];matches={p:[] for p in private}
def proj(w):
 v=basis.inverted()@(w-pos)
 if v.z>=0: return None
 return [450+(325/tan)*v.x/-v.z,325-(325/tan)*v.y/-v.z,float(-v.z)]
for name,vis in plan["visibility"].items():
 if not vis:continue
 o=bpy.data.objects[name].evaluated_get(dg); mesh=o.data; mesh.calc_loop_triangles()
 verts=[o.matrix_world@v.co for v in mesh.vertices]
 for t in mesh.loop_triangles:
  p=[verts[i] for i in t.vertices];a,b,c=p
  mat=o.material_slots[mesh.polygons[t.polygon_index].material_index].material.name
  attrs=dict(object=name,face=t.polygon_index,loop=t.index,material=mat)
  e1=b-a;e2=c-a
  h=r.cross(e2); det=e1.dot(h)
  if abs(det)>1e-14:
   s=pos-a;u=s.dot(h)/det;v=r.dot(s.cross(e1))/det; distance=e2.dot(s.cross(e1))/det
   bary=[1-u-v,u,v]
   if distance>0 and min(bary)>-.0008:rows.append(dict(**attrs,distance=distance,bary=bary,inside=bool(min(bary)>=0)))
  p0=[[p.x,p.z,-p.y] for p in p]
  for addr,item in private.items():
   if not addr.startswith(mat+":"):continue
   for perm in itertools.permutations(range(3)):
    err=max(abs(p0[perm[i]][j]-item["corners"][i][j]) for i in range(3) for j in range(3))
    if err<1e-6:matches[addr].append(dict(**attrs,coord_error=err,projected_viewport=[proj(p[i]) for i in perm]))
rows.sort(key=lambda q:q["distance"])
assert digest(src)==plan["source_sha256"]
(C/f"A-Blender-{k}.json").write_text(json.dumps(dict(source_sha=digest(src),ray_dir=list(r),physical_xy=data["physical_xy"],hits=rows,mapped_candidates=matches),indent=2)+"\n")
print(k,len(rows),[(q["face"],q["material"],q["distance"],q["inside"]) for q in rows])
