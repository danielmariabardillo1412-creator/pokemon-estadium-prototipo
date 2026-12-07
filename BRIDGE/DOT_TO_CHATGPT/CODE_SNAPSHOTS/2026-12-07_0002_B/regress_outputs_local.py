"""A/B existing CPU compiler against isolated output-selection candidate."""
from hashlib import file_digest
import importlib.util
import json
from pathlib import Path
import sys
import compile_graph as candidate

def read(p):
    return json.loads(p.read_bytes())

base, audit = map(Path, sys.argv[1:3])
spec = importlib.util.spec_from_file_location('original_graph', base)
stock = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stock)
c = audit / "Phase03C"
models = audit / "Phase03/Models"
rows = []
for dex in ("010","011","098"):
    case = read(Path(__file__).with_name(dex+".json"))
    origin = Path(read(models/dex/"Result.json")["folder"])
    assets = read(origin/"Asset.json")
    doc = read(origin/"MaterialSidecar.json")
    root = c/("UV_World_Mix" if dex=="098" else "UV_Mix")
    job = next(j for j in read(root/"Queue.json")["jobs"] if f'{j["dex"]:03}'==dex)
    prior = dict(doc, route_b_groups=True, verified_ocio_luma=[.2126,.7152,.0722],
                 verified_uv0=job["verified_uv0"])
    ref = c/("WorldContracts" if dex=="098" else "UVContracts")/(dex+".json")
    old_contract = read(ref)
    new_contract = dict(old_contract,output_contract=case["output_contract"])
    assigned = {m["name"] for m in assets["glb"]["materials"]}
    for m in doc["materials"]:
        if m["name"] not in assigned: continue
        v = dict(dex=int(dex),material=m["name"],source_sha256=case["source_sha256"])
        try:
            q = stock.Graph(m,dict(prior,verified_contract=old_contract)).compile()
            v["historical"]="compiled"
        except (ValueError,TypeError,KeyError) as e:
            q=None
            v["historical"]=str(e)
        try:
            n = candidate.Graph(m,dict(prior,verified_contract=new_contract,
                                       reference_target="CYCLES")).compile()
            v["candidate"]="compiled"
            v["selected_output"]=n.pop("selected_output")
            v["compiled_ast_equal"]=n==q
        except (ValueError,TypeError,KeyError) as e:
            v["candidate"]=str(e)
        rows.append(v)
print(json.dumps(rows,ensure_ascii=True,indent=2))
if any(v["historical"]!=v["candidate"] or v.get("compiled_ast_equal") is False for v in rows):
    raise SystemExit(2)
