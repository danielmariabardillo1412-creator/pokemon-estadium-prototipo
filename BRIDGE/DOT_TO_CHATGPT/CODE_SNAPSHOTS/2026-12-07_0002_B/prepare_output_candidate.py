"""Build B candidates from reviewed baseline bytes without editing StadiumLab."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("baseline", type=Path)
p.add_argument("destination", type=Path)
a = p.parse_args()
a.destination.mkdir(parents=True, exist_ok=True)
assert a.destination.resolve() != a.baseline.resolve()
phase = a.baseline / "BiochaoPhase03C"
material = a.baseline / "BiochaoMaterialGraph"
def put(name, s):
    (a.destination / name).write_text(s, encoding="utf-8", newline="\n")

def baseline(path):
    print(path.name, sha256(path.read_bytes()).hexdigest())
    return path.read_text(encoding="utf-8")

cc = baseline(material / "compile_graph.py")
start = cc.index("    def compile(self):")
end = cc.index("    def principled(self,name):", start)
cc = cc[:start]+'''    def compile(self):
        contract=self.doc.get("verified_contract",{})
        output_contract=contract.get("output_contract") if isinstance(contract,dict) else None
        selected=material_output(self.M["name"], self.nodes, output_contract,
                                 self.doc.get("reference_target"), self.doc.get("source_sha256"))
        o=selected["name"]
        src=self.links.get((o,"Surface"))
        ck(src and [src[0],self.source_ids[(o,"Surface")],src[1]]==selected["surface"],
           "RNA/sidecar Surface link mismatch")
        ck(not any(k[0]==o and k[1]!="Surface" for k in self.links),"additional output closure")
        actual=self.n(src[0])
        ck(not actual["mute"],"muted Surface closure")
        if actual["type"]=="ShaderNodeGroup" and self.doc.get("route_b_groups"):
            name=actual.get("group")
            group=self.doc.get("groups",{}).get(name)
            group_rna=output_contract.get("groups",{}).get(name)
            ck(group and isinstance(group_rna,dict),"missing shader group identity")
            ends=[n["name"] for n in group["nodes"] if n["type"]=="NodeGroupOutput"]
            ck(set(group_rna)==set(ends) and all(type(v) is bool for v in group_rna.values()),
               "RNA/sidecar group output mismatch")
            active=[n for n in ends if group_rna[n]]
            ck(len(active)==1,"ambiguous shader group output")
            links=[l for l in group["links"] if
                   l["target"][:2]==[active[0],self.source_ids[(o,"Surface")]]]
            ck(len(links)==1,"unresolved shader group closure")
            link=links[0]["source"]
            inner=dict(group,name=self.M["name"],render_method=self.M["render_method"],cull=self.M["cull"])
            child=Graph(inner,self.doc,(self,src[0]))
            ck(child.n(link[0])["type"]=="ShaderNodeBsdfPrincipled" and link[2]=="BSDF"
               and not child.n(link[0])["mute"],"unsupported group shader closure")
            result=child.principled(link[0])
            selected.update(group=name,group_instance=src[0],group_output=active[0],final_bsdf=link[0])
        else:
            ck(actual["type"]=="ShaderNodeBsdfPrincipled" and src[1]=="BSDF",
               "unsupported selected Surface closure "+actual["type"])
            result=self.principled(src[0])
            selected["final_bsdf"]=src[0]
        result["selected_output"]=selected
        return result
''' + cc[end:]
cc=cc.replace("from uv_program import build as uv_program","from uv_program import build as uv_program\nfrom active_material_output import material_output")
cc=cc.replace("contract=None,verified_uv0=False):","contract=None,verified_uv0=False,reference_target=None):")
cc=cc.replace('doc["route_b_groups"]=route_b_groups','doc["route_b_groups"]=route_b_groups\n    doc["reference_target"]=reference_target')
put("compile_graph.py",cc)
shutil.copyfile(material / "uv_program.py", a.destination / "uv_program.py")
shutil.copyfile(Path(__file__).with_name("active_material_output.py"), a.destination / "active_material_output.py")
x=baseline(phase / "extract_contract.py")
old='out.write_text(json.dumps(dict(source_sha256=expected,materials=graph,groups=groups,objects=objects)'
assert old in x
inject='''def outputs(tree):
    return dict(outputs=[dict(name=n.name,target=n.target,active=n.is_active_output,
                  links={s.identifier:[[l.from_node.name,l.from_socket.identifier,l.from_socket.name]
                                      for l in s.links] for s in n.inputs if s.is_linked})
                 for n in tree.nodes if n.type=="OUTPUT_MATERIAL"],
                selected={key:getattr(tree.get_output_node(key),"name",None)
                          for key in ("ALL","EEVEE","CYCLES")})
output_contract=dict(schema="blender-rna-output-v1",blender_version=list(bpy.app.version),
    source_sha256=expected,materials={m.name:outputs(m.node_tree) for m in bpy.data.materials if m.node_tree},
    groups={g.name:{n.name:n.is_active_output for n in g.nodes if n.type=="GROUP_OUTPUT"}
            for g in bpy.data.node_groups if g.bl_idname=="ShaderNodeTree"})
'''
# Only this candidate writes its receipt next to the isolated script.
x=x.replace('Path("F:/StadionLab/StadiumHD_Biochao_Audit/Phase03C").resolve()', 'Path(__file__).resolve().parent')
x=x.replace(old,inject+old[:-1]+',output_contract=output_contract)')
put("extract_contract.py",x)
ref=baseline(phase / "render_matched_reference_blender.py")
start=ref.index("    active=[n for n in t.nodes if n.type==")
end=ref.index("\n",ref.index("no unique Cycles output",start))+1
remaining=ref[end:]
assert "active[0]" in remaining
ref=ref[:start]+'''    selected=t.get_output_node("CYCLES")
    if selected is None:raise ValueError("no Cycles output")
'''+remaining.replace("active[0]","selected",1)
put("render_matched_reference_blender.py",ref)
