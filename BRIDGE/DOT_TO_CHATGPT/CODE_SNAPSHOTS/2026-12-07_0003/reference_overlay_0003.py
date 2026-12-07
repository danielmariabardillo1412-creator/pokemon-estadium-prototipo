"""Produce a reference-only overlay from the verified 0002 Blender script."""
from pathlib import Path
import sys
from instrument_0003 import one

def make(s):
    s=one(s,'scene.cycles.samples=6;scene.cycles.use_denoising=False',
      'scene.cycles.samples=6;scene.cycles.use_denoising=False\n'
      'if q["audit_pass"] in ("coverage_narrow","id_narrow","uv_narrow"):scene.cycles.filter_width=0.01')
    s=one(s,'for m in mats.values():','for m in mats.values():')
    s=one(s,'    if c.is_linked:t.links.new(c.links[0].from_socket,e.inputs["Color"])',
        '''    if q["audit_pass"]=="uv_narrow":
        upstream=set()
        def visit(socket):
            for link in socket.links:
                n=link.from_node
                if n in upstream:continue
                upstream.add(n)
                for pin in n.inputs:visit(pin)
        visit(c)
        images=[x for x in upstream if x.type=="TEX_IMAGE"]
        if len(images)!=1 or len(images[0].inputs["Vector"].links)!=1:
            raise ValueError(f"{m.name} cannot resolve sole image input")
        t.links.new(images[0].inputs["Vector"].links[0].from_socket,e.inputs["Color"])
        t.links.new(e.outputs[0],surface)
        continue
    if q["audit_pass"]=="id_narrow":
        z=q["audit_programs"][m.name]
        e.inputs["Color"].default_value=(z/32, z*z/256, 0,1)
        t.links.new(e.outputs[0],surface)
        continue
    if q["audit_pass"]=="geometry":
        e.inputs["Color"].default_value=(1,1,1,1)
        t.links.new(e.outputs[0],surface)
        continue
    if c.is_linked:t.links.new(c.links[0].from_socket,e.inputs["Color"])''')
    s=one(s,'scene.render.filepath=str(out)', '''
if q["audit_pass"]=="uv_narrow":
    scene.render.image_settings.file_format="OPEN_EXR"
    scene.render.image_settings.color_depth="32"
scene.render.filepath=str(out)''')
    s=one(s,'bpy.ops.render.render(write_still=True)',  '''bpy.context.view_layer.update()
def m4(m):return [list(map(float,row)) for row in m]
deps=bpy.context.evaluated_depsgraph_get()
camera=cam.evaluated_get(deps)
world=camera.matrix_world.copy()
projection=camera.calc_matrix_camera(deps,x=scene.render.resolution_x,y=scene.render.resolution_y,
    scale_x=scene.render.pixel_aspect_x,scale_y=scene.render.pixel_aspect_y)
authority=dict(camera_world=m4(world),view=m4(world.inverted()),projection=m4(projection),
    model={o.name:m4(o.evaluated_get(deps).matrix_world) for o in scene.objects if o.type=="MESH" and not o.hide_render},
    near_far=[camera.data.clip_start,camera.data.clip_end],vertical_fov=camera.data.angle_y,
    resolution=[scene.render.resolution_x,scene.render.resolution_y], filter_type=scene.cycles.pixel_filter_type, filter_width=scene.cycles.filter_width,
    pixel_aspect=[scene.render.pixel_aspect_x,scene.render.pixel_aspect_y],
    yaw=q["audit_yaw"],tick=q["audit_tick"],label=q["label"],samples=scene.cycles.samples,
    pose="REST", engine=scene.render.engine, color_profile="Standard",exposure=0,gamma=1)
bpy.ops.render.render(write_still=True)''')
    return one(s,'original_unchanged=True,blender_frame=scene.frame_current,visible_materials=sorted(mats)',
      'original_unchanged=True,blender_frame=scene.frame_current,visible_materials=sorted(mats),camera=authority,audit_pass=q["audit_pass"]')

if __name__=="__main__":
    src,dst=map(Path,sys.argv[1:])
    with dst.open("x",encoding="utf-8",newline="\n") as f:f.write(make(src.read_text(encoding="utf-8")))
