"""Checked bridge between Blender's target-specific RNA output and the sidecar."""
import re

VERSION = "blender-rna-output-v1"
TARGETS = {"ALL", "CYCLES", "EEVEE"}


def material_output(material, sidecar_nodes, contract, target, source_sha):
    def ok(value, reason):
        if not value:
            raise ValueError(f"{target}: {reason}")
    ok(target in TARGETS, "unsupported engine target")
    ok(isinstance(contract, dict) and contract.get("schema") == VERSION and
       contract.get("blender_version") == [5, 1, 2] and
       isinstance(source_sha, str) and re.fullmatch(r"[a-f0-9]{64}", source_sha) and
       contract.get("source_sha256") == source_sha, "missing, stale, or mismatched RNA output contract")
    table = contract.get("materials")
    ok(isinstance(table, dict) and isinstance(table.get(material), dict),
       "no RNA output record")
    row = table[material]
    outputs = row.get("outputs")
    selected = row.get("selected")
    ok(isinstance(outputs, list) and isinstance(selected, dict) and target in selected
       and all(isinstance(n, dict) and isinstance(n.get("name"), str)
               and n.get("target") in TARGETS and type(n.get("active")) is bool
               and isinstance(n.get("links"), dict) for n in outputs),
       "invalid RNA output data")
    ok(len({n["name"] for n in outputs}) == len(outputs)
       and {n["name"] for n in outputs} == {n["name"] for n in sidecar_nodes.values()
                                           if n["type"] == "ShaderNodeOutputMaterial"},
       "sidecar/RNA output identity mismatch")
    eligible = [n for n in outputs if n["target"] == target] or [
        n for n in outputs if n["target"] == "ALL"]
    ok(eligible and selected[target] is not None, "no output for profile")
    if len(eligible) != 1:
        eligible = [n for n in eligible if n["active"]]
    ok(len(eligible) == 1, "ambiguous output for profile")
    node = eligible[0]
    ok(node["name"] == selected[target], "RNA selection disagrees with unambiguous candidates")
    ok(not sidecar_nodes[node["name"]].get("mute"), "selected output muted")
    ok(not set(node["links"]) - {"Surface"}, "additional output closure")
    surface = node["links"].get("Surface")
    ok(isinstance(surface, list) and len(surface) == 1 and
       isinstance(surface[0], list) and len(surface[0]) == 3 and
       all(isinstance(v, str) for v in surface[0]), "selected Surface empty or ambiguous")
    return dict(name=node["name"], type="ShaderNodeOutputMaterial", target=node["target"],
                active=node["active"], profile=target, surface=surface[0],
                authority="Blender 5.1.2 ShaderNodeTree.get_output_node")
