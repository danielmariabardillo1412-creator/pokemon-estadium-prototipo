"""Offset the measured Blender camera via its projection, render detached reference planes."""
import bpy, hashlib, json, math, sys
from pathlib import Path
from array import array
from mathutils import Vector

def hashfile(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def xyz(x,y,z):return Vector((x,-z,y))
def setup(scene,w,h):
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU";scene.cycles.samples=6
    scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=False
    scene.cycles.pixel_filter_type="BLACKMAN_HARRIS";scene.cycles.filter_width=.01
    scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1
    scene.render.use_border=False
    scene.render.threads_mode="FIXED";scene.render.threads=1
    scene.render.use_compositing=False;scene.render.use_sequencer=False
    scene.render.film_transparent=True;scene.render.dither_intensity=0
    scene.view_settings.view_transform="Standard";scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.render.image_settings.file_format="OPEN_EXR";scene.render.image_settings.color_mode="RGBA"
    scene.render.image_settings.color_depth="32"
def take(scene,cam,w,h):
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    return cam.calc_matrix_camera(dg,x=w,y=h,scale_x=1,scale_y=1)
def ndc(p,point):
    q=p@Vector((*point,1.));return Vector((q.x/q.w,q.y/q.w))
def match_offsets(scene,cam,w,h,dx,dy):
    data=cam.data;data.shift_x=0;data.shift_y=0
    b=take(scene,cam,w,h);p=ndc(b,(0,0,-10))
    data.shift_x=.125;data.shift_y=.125
    t=ndc(take(scene,cam,w,h),(0,0,-10))
    if abs(t.x-p.x)<1e-6 or abs(t.y-p.y)<1e-6:raise ValueError("unusable sensor shift")
    data.shift_x=(-2*dx/w)*.125/(t.x-p.x); data.shift_y=(2*dy/h)*.125/(t.y-p.y)
    a=take(scene,cam,w,h)
    for pt in ((0,0,-10),(.1,.2,-4),(-1,1,-2)):
        d=ndc(a,pt)-ndc(b,pt)
        if abs(d.x*w/2+dx)>1e-4 or abs(d.y*h/2-dy)>1e-4:raise ValueError("camera shift mismatch")
    return [list(row) for row in a]
def camera(scene):
    cam=bpy.data.objects.new("sample test camera",bpy.data.cameras.new("sample test camera"))
    scene.collection.objects.link(cam);scene.camera=cam;cam.data.sensor_fit="VERTICAL"
    return cam
def rgba(path,w,h):
    img=bpy.data.images.load(str(path),check_existing=False)
    if list(img.size)!=[w,h] or img.channels!=4 or not img.is_float:raise ValueError("wrong float capture")
    raw=array("f",[0])*len(img.pixels)
    img.pixels.foreach_get(raw);bpy.data.images.remove(img)
    return raw
def run(plan,out):
    opts=json.loads(plan.read_bytes());scene=bpy.context.scene
    original=Path(bpy.data.filepath)
    out.mkdir(exist_ok=False)
    if opts["kind"]=="fixture":
        for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
        w,h=32,24;cam=camera(scene);cam.data.type="ORTHO";cam.data.ortho_scale=2;cam.location=(0,0,3)
        bpy.ops.mesh.primitive_plane_add(size=10)
        mesh=bpy.context.object
        mat=bpy.data.materials.new("analytic world ramp");mat.use_nodes=True;mesh.data.materials.append(mat)
        tree=mat.node_tree
        src=tree.nodes.new("ShaderNodeNewGeometry");vm=tree.nodes.new("ShaderNodeVectorMath");vm.operation="MULTIPLY_ADD"
        vm.inputs[1].default_value=(.2,.2,0);vm.inputs[2].default_value=(.5,.5,.5)
        tree.links.new(src.outputs["Position"],vm.inputs[0])
        em=tree.nodes.new("ShaderNodeEmission");tree.links.new(vm.outputs[0],em.inputs["Color"])
        tree.links.new(em.outputs[0],tree.get_output_node("CYCLES").inputs["Surface"])
        jobs=[dict(label="fixture",eye=None)]
    else:
        if original.resolve()!=Path(opts["source"]).resolve() or hashfile(original)!=opts["source_sha256"]:
            raise ValueError("unverified Blender source")
        if bpy.context.preferences.filepaths.use_scripts_auto_execute:raise ValueError("autoexec")
        cam=camera(scene);w,h=900,650;jobs=opts["views"]
        vis=opts["visibility"]; mats={}
        for o in scene.objects:
            if o.type=="ARMATURE":o.data.pose_position="REST"
            if o.type=="LIGHT":o.hide_render=True
            if o.type!="MESH":continue
            if o.name not in vis and not o.hide_render:raise ValueError("unmatched visibility")
            o.hide_render=not vis.get(o.name,False)
            if not o.hide_render:
                for slot in o.material_slots:
                    if slot.material:mats[slot.material.name]=slot.material
        for mat in mats.values():
            t=mat.node_tree;output=t.get_output_node("CYCLES")
            surf=output.inputs["Surface"];b=surf.links[0].from_node
            if b.type!="BSDF_PRINCIPLED":raise ValueError("unverified closure")
            color,alpha=b.inputs["Base Color"],b.inputs["Alpha"]
            if alpha.is_linked or alpha.default_value!=1:raise ValueError("opaque-only fixture")
            em=t.nodes.new("ShaderNodeEmission")
            if color.is_linked:t.links.new(color.links[0].from_socket,em.inputs["Color"])
            else:em.inputs["Color"].default_value=color.default_value
            t.links.new(em.outputs[0],surf)
    setup(scene,w,h); receipts=[]
    for job in jobs:
        if job["eye"] is not None:
            cam.location=xyz(*job["eye"])
            cam.rotation_euler=xyz(*job["look"]).to_track_quat("-Z","Y").to_euler()
            cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(42)/2))
            cam.data.clip_start,cam.data.clip_end=job["clip"]
        for n,(dx,dy) in enumerate(opts["offsets"]):
            proj=match_offsets(scene,cam,w,h,dx,dy)
            fn=out/f"{job['label']}-{n}"
            scene.render.filepath=str(fn.with_suffix(".exr"));bpy.ops.render.render(write_still=True)
            data=rgba(fn.with_suffix(".exr"),w,h)
            if opts["kind"]=="fixture":
                world=cam.matrix_world; inv=take(scene,cam,w,h).inverted()
                err=[]
                for x,y in ((2,3),(15,12),(27,17)):
                    off=(y*w+x)*4
                    ray=world@ (inv @ Vector((2*(x+.5)/w-1,2*(y+.5)/h-1,0,1.)))
                    ex=(ray.x*.2+.5,ray.y*.2+.5)
                    err.extend(abs(a-b) for a,b in zip(ex,data[off:off+2],strict=True))
                if max(err)>.00025:raise ValueError(f"offset ramp does not match: {max(err)}")
            else:err=[]
            with fn.with_suffix(".float").open("xb") as f:data.tofile(f)
            receipts.append(dict(label=job["label"],sample=n,offset=[dx,dy],projection=proj,
                observed_fixture_error=max(err) if err else None,sha256=hashfile(fn.with_suffix(".float"))))
    if opts["kind"]!="fixture" and hashfile(original)!=opts["source_sha256"]:raise ValueError("source changed")
    (out/"Reference.json").write_text(json.dumps(receipts,indent=2)+"\n")

if __name__=="__main__":
    p,o=map(Path,sys.argv[sys.argv.index("--")+1:])
    run(p,o)
