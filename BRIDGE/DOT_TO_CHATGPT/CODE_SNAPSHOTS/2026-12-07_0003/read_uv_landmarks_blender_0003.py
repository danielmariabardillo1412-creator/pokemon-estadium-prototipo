"""Read diagnostic float UV images with Blender's EXR loader."""
import bpy, hashlib, json, sys
from pathlib import Path
w=Path(__file__).parent
doc=json.loads((w/"010-UVLandmarks.json").read_bytes())
res=[]
for f in doc["views"]:
    p=w/"010-Blender-uv_narrow"/(f["label"]+".exr")
    rec=json.loads(p.with_suffix(".json").read_bytes())
    if hashlib.sha256(p.read_bytes()).hexdigest()!=rec["image_sha256"]:raise ValueError("unverified EXR")
    im=bpy.data.images.load(str(p),check_existing=False)
    width,height=map(int,im.size)
    if (width,height)!=(900,650) or im.channels!=4 or not im.is_float:raise ValueError("expected RGBA32F")
    from array import array
    data=array("f",[0])*len(im.pixels)
    im.pixels.foreach_get(data)
    for z in f["samples"]:
        offset=((height-1-z["y"])*width+z["x"])*4
        z["blender_shader_uv_alpha"]=list(data[offset:offset+4])
    bpy.data.images.remove(im)
    res.append(f)
(w/"010-UVReadback.json").write_text(json.dumps(res,indent=2)+"\n")
