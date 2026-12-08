"""Evaluate source Blender material Base Color at exact UVs from source rays.

A constant-UV coupon for each ray removes spatial jitter from material
evaluation. Geometry/occlusion are certified separately by the direct ray.
"""
import bpy, hashlib, importlib.util, json, sys
from pathlib import Path
C=Path(__file__).parent
k=sys.argv[sys.argv.index("--")+1]
assert k in ("010","011")
src=Path(bpy.data.filepath)
q=json.loads((C/f"Blender-Point-{k}.json").read_bytes())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src)==q["source_sha"] and not bpy.context.preferences.filepaths.use_scripts_auto_execute
spec=importlib.util.spec_from_file_location("ref04",C.parent/"Stadium03C-0004"/"blender_samples_0004.py")
ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
scene=bpy.context.scene
for ob in list(scene.objects):ob.hide_render=True
mats={}
for z in q["samples"]:
 h=z["hit"];name=h["material"]
 if name in mats:continue
 m=bpy.data.materials[name].copy();t=m.node_tree
 a=t.get_output_node("CYCLES").inputs["Surface"];b=a.links[0].from_node
 assert b.type=="BSDF_PRINCIPLED" and not b.inputs["Alpha"].is_linked and b.inputs["Alpha"].default_value==1
 color=b.inputs["Base Color"];em=t.nodes.new("ShaderNodeEmission")
 if color.is_linked:t.links.new(color.links[0].from_socket,em.inputs["Color"])
 else:em.inputs["Color"].default_value=color.default_value
 t.links.new(em.outputs[0],a);mats[name]=m
stages=json.loads((C/"Stages.json").read_bytes())[k.encode("utf-8").decode()]["rows"]; coupons=[(z,z["hit"]["uv_sets"]["Attribute"][0],"SOURCE_RAY") for z in q["samples"]]
for z,a in zip(q["samples"],stages,strict=True):
 if a["stage"]=="IDENTITY":continue
 gx,gy=a["gpu"]["side"]["uv"][2:];coupons.append((z,[gx,1-gy],"FIXED_GPU_UV"))
cols=4;rows=(len(coupons)+cols-1)//cols
for i,(z,uv,mode) in enumerate(coupons):
 h=z["hit"]; u=h["uv_sets"]
 assert set(u)=={"Attribute"}
 x,y=i%cols,i//cols
 me=bpy.data.meshes.new("Constant UV")
 me.from_pydata([(x+.1,y+.1,0),(x+.9,y+.1,0),(x+.9,y+.9,0),(x+.1,y+.9,0)],[],[(0,1,2,3)])
 me.update();me.materials.append(mats[h["material"]])
 layer=me.uv_layers.new(name="Attribute");layer.active_render=True
 for j in range(len(me.loops)):layer.data[j].uv=uv
 ob=bpy.data.objects.new("Coupon",me);scene.collection.objects.link(ob)
cam=ref.camera(scene);cam.location=(cols/2,rows/2,3);cam.data.type="ORTHO";cam.data.ortho_scale=rows
cam.data.clip_start=.01;cam.data.clip_end=10
w,h=cols*16,rows*16
ref.setup(scene,w,h)
scene.cycles.samples=1
p=C/f"Private-Coupons-{k}.exr"
scene.render.filepath=str(p)
bpy.ops.render.render(write_still=True)
pix=ref.rgba(p,w,h);out=[]
for i,(z,uv,mode) in enumerate(coupons):
 x,y=(i%cols)*16+8,(i//cols)*16+8
 raw=list(pix[(y*w+x)*4:(y*w+x)*4+4]);assert raw[3]==1
 spread=max(abs(raw[c]-pix[((y+dy)*w+x+dx)*4+c]) for c in range(4) for dx,dy in ((-1,0),(0,1),(1,-1)));print(i,raw,spread);assert spread<0.00015
 out.append(dict(x=z["x"],y=z["y"],sample=z["sample"],mode=mode,base_linear=raw,spatial_spread=spread))
assert sha(src)==q["source_sha"]
(C/f"Blender-Actual-{k}.json").write_text(json.dumps(dict(source_sha=q["source_sha"],method="Cycles source Base Color on spatially constant baked-per-ray input UV, geometry not rendered",blender=bpy.app.version_string,results=out),indent=2)+"\n")
