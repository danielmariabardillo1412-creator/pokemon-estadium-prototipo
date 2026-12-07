"""Blender-original, neutral base-color reference for a checked DX11 camera."""
import hashlib, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def blender_coordinates(x,y,z):return Vector((x,-z,y))

contract,output=sys.argv[sys.argv.index("--")+1:]
q=json.loads(Path(contract).read_text(encoding="utf-8-sig"))
original=Path(bpy.data.filepath).resolve()
out=Path(output).resolve()
assert out.parent.is_relative_to(Path("F:/StadionLab/StadiumHD_Biochao_Audit/Phase03C/MatchedReference").resolve())
assert not out.exists() and not out.with_suffix(".json").exists()
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
assert original==Path(q["source"]).resolve() and sha(original)==q["source_sha256"]
scene=bpy.context.scene
for o in scene.objects:
    if o.type=="ARMATURE":o.data.pose_position="REST"
    if o.type=="MESH":
        if o.name not in q["source_visibility"] and not o.hide_render:
            raise ValueError(f"unmatched source visibility: {o.name}")
        o.hide_render=not q["source_visibility"].get(o.name,False)
    if o.type=="LIGHT":o.hide_render=True
mats={}
for o in scene.objects:
    if o.type=="MESH" and not o.hide_render:
        for slot in o.material_slots:
            if slot.material:mats[slot.material.name]=slot.material
if set(mats)!=set(q["draw_modes"]):raise ValueError(f"diagnostic needs complete matched materials; found {sorted(mats)}")
for m in mats.values():
    if not m.use_nodes:raise ValueError("non-node material")
    t=m.node_tree
    active=[n for n in t.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output and n.target in ("ALL","CYCLES")]
    if len(active)!=1:raise ValueError("no unique Cycles output")
    surface=active[0].inputs["Surface"]
    if len(surface.links)!=1 or surface.links[0].from_node.type!="BSDF_PRINCIPLED":
        raise ValueError(f"unmatched source closure: {m.name}")
    bsdf=surface.links[0].from_node
    e=t.nodes.new("ShaderNodeEmission")
    c=bsdf.inputs["Base Color"]; a=bsdf.inputs["Alpha"]
    if c.is_linked:t.links.new(c.links[0].from_socket,e.inputs["Color"])
    else:e.inputs["Color"].default_value=c.default_value
    if a.is_linked or a.default_value!=1:
        transparent=t.nodes.new("ShaderNodeBsdfTransparent"); mix=t.nodes.new("ShaderNodeMixShader")
        t.links.new(transparent.outputs[0],mix.inputs[1]);t.links.new(e.outputs[0],mix.inputs[2])
        if a.is_linked:t.links.new(a.links[0].from_socket,mix.inputs[0])
        else:mix.inputs[0].default_value=a.default_value
        t.links.new(mix.outputs[0],surface)
    else:t.links.new(e.outputs[0],surface)
cam=bpy.data.objects.new("DX11 pinned camera",bpy.data.cameras.new("DX11 pinned lens"))
scene.collection.objects.link(cam);scene.camera=cam
cam.location=blender_coordinates(*q["eye_gltf"])
cam.rotation_euler=blender_coordinates(*q["look_direction_gltf"]).to_track_quat("-Z","Y").to_euler()
cam.data.sensor_fit="VERTICAL"
cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(q["vertical_fov_deg"])/2))
cam.data.clip_start,cam.data.clip_end=q["clip"]
scene.view_settings.view_transform="Standard";scene.view_settings.exposure=0;scene.view_settings.gamma=1
scene.render.engine="CYCLES"; scene.cycles.device="CPU"
scene.cycles.samples=6;scene.cycles.use_denoising=False
scene.render.threads_mode="FIXED";scene.render.threads=1
scene.render.resolution_x,scene.render.resolution_y=q["resolution"]
scene.render.resolution_percentage=100
scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1
scene.render.use_border=False
scene.render.use_compositing=False;scene.render.use_sequencer=False
scene.render.film_transparent=True
scene.render.dither_intensity=0
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA"
scene.render.filepath=str(out)
bpy.ops.render.render(write_still=True)
assert sha(original)==q["source_sha256"]
out.with_suffix(".json").write_text(json.dumps(dict(contract_sha256=sha(Path(contract)),image_sha256=sha(out),
    reference="Blender authored graph minus lighting, rest pose; not an approval",
    original_unchanged=True,blender_frame=scene.frame_current,visible_materials=sorted(mats)),indent=2))
