"""Read the UV node groups underlying verified source material bindings, without rendering."""
import bpy,sys,json,hashlib
from pathlib import Path
C=Path(__file__).parent
k=sys.argv[sys.argv.index("--")+1]
r=json.loads((C/f"Blender-Point-{k}.json").read_bytes())
src=Path(bpy.data.filepath)
with src.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==r["source_sha"]
def default(s):
 a=getattr(s,"default_value",None)
 if a is None or isinstance(a,(int,float,str,bool)):return a
 try:return [float(x) for x in a]
 except (TypeError,ValueError):return None
def graph(tree):
 nodes={}
 for n in tree.nodes:
  info=dict(type=n.type,inputs=[(s.name,s.identifier,default(s)) for s in n.inputs if not s.is_linked],outputs=[(s.name,s.identifier,default(s)) for s in n.outputs])
  for f in ("operation","vector_type","uv_map"):
   if hasattr(n,f):info[f]=getattr(n,f)
  if n.type=="GROUP":info["subgroup"]=graph(n.node_tree)
  nodes[n.name]=info
 return dict(nodes=nodes,links=[[x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier] for x in tree.links])
out={}
for m in r["graphs"]:
 mat=bpy.data.materials[m]
 out[m]={n.name:graph(n.node_tree) for n in mat.node_tree.nodes if n.type=="GROUP"}
(C/f"Groups-{k}.json").write_text(json.dumps(out,indent=2))
