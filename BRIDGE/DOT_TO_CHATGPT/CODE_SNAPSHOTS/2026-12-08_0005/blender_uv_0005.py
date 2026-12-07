"""Render actual Blender base-image coordinates at the same four measured offsets."""
from pathlib import Path
import sys,json
W=Path(__file__).parent
P=W.parent/"Stadium03C-0004"
def run(d):
    k=f"{d:03}"
    plan=json.loads((P/f"RefPlan-{k}.json").read_bytes());name={10:"BodyVco01",11:"Eye",98:"Body00"}[d]
    src=(P/"blender_samples_0004.py").read_text()
    hook='            if color.is_linked:t.links.new(color.links[0].from_socket,em.inputs["Color"])'
    new='''            if mat.name==TARGET:
                visited=set()
                def visit(pin):
                    for link in pin.links:
                        n=link.from_node
                        if n in visited:continue
                        visited.add(n)
                        for inp in n.inputs:visit(inp)
                visit(color)
                imgs=[n for n in visited if n.type=="TEX_IMAGE"]
                if len(imgs)!=1 or len(imgs[0].inputs["Vector"].links)!=1:
                    raise ValueError(f"{mat.name} does not expose a single image vector")
                t.links.new(imgs[0].inputs["Vector"].links[0].from_socket,em.inputs["Color"])
            elif color.is_linked:t.links.new(color.links[0].from_socket,em.inputs["Color"])'''
    if src.count(hook)!=1:raise ValueError("unexpected audited reference")
    scope={"__name__":"blender_uv","TARGET":name}
    exec(compile(src.replace(hook,new),"blender_uv","exec"),scope)
    scope["run"](P/f"RefPlan-{k}.json",W/f"UVRef-{k}")
if __name__=="__main__":run(int(sys.argv[-1]))
