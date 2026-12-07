"""Blender 5.1.2 background probe; no source files written."""
import bpy
import json
import sys
from pathlib import Path

assert bpy.app.version == (5, 1, 2), bpy.app.version_string
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
out = Path(sys.argv[sys.argv.index("--") + 1])
results = dict(version=bpy.app.version_string, engine=bpy.context.scene.render.engine,
               synthetic={}, real={})
targets = ("ALL", "CYCLES", "EEVEE")


def describe(t):
    return dict(outputs=[dict(name=n.name, target=n.target, active=n.is_active_output,
                   surface=[(l.from_node.bl_idname, l.from_socket.identifier)
                            for l in n.inputs["Surface"].links])
                for n in t.nodes if n.type == "OUTPUT_MATERIAL"],
                selected={k: getattr(t.get_output_node(k), "name", None) for k in targets})


def test(name, config, activate=()):
    tree = bpy.data.materials.new(name)
    tree.use_nodes = True
    t = tree.node_tree
    t.nodes.clear()
    for label, target in config:
        n = t.nodes.new("ShaderNodeOutputMaterial")
        n.name = label
        n.target = target
    for label in activate:
        t.nodes[label].is_active_output = True
    results["synthetic"][name] = describe(t)


test("all_only", [("general","ALL")])
test("specific_vs_all", [("general","ALL"),("specific","CYCLES")], ["general"])
test("three_targets", [("general","ALL"),("cycle","CYCLES"),("eevee","EEVEE")])
test("two_cycle", [("cycle1","CYCLES"),("cycle2","CYCLES")], ["cycle2"])
test("cycles_only", [("cycle","CYCLES")])
test("empty", [])
g = bpy.data.node_groups.new("Audit synthetic group", "ShaderNodeTree")
g.nodes.new("NodeGroupOutput").name = "one"
g.nodes.new("NodeGroupOutput").name = "two"
g.nodes["two"].is_active_output = True
results["synthetic"]["group"] = {n.name:n.is_active_output for n in g.nodes}
for m in bpy.data.materials:
    if m.use_nodes and m.name not in results["synthetic"]:
        results["real"][m.name] = describe(m.node_tree)
out.write_text(json.dumps(results, indent=2), encoding="utf-8")
