"""Reconcile material-program gains with actual DX11 draw receipts, not previews."""
import collections
import json
from pathlib import Path
import sys

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def reconcile(root):
    audit = load(root / "Audit.json")
    blockers = {(q["dex"], q["material"]): group["reason"]
                for group in audit["unsupported"] for q in group["items"]}
    rows = {q["dex"]: q for q in audit["model_coverage"]}
    base = audit["stats"]["supported_subgraphs"]
    assert base + len(blockers) == audit["stats"]["materials"]
    confirmed = set()
    stages = {}
    for family in ("UV_Mix", "UV_World_Mix"):
        stage = root / family
        families = load(stage / "Queue.json")["jobs"]
        added, counted, planned, absent = set(), set(), set(), set()
        for job in families:
            dex = job["dex"]
            wanted = {(dex,m) for m in job["gains"]} & blockers.keys()
            planned.update(wanted)
            location = stage / f"{dex:03}" / "Witness.json"
            if not location.exists():
                continue
            witness = load(location)
            if witness.get("status") != "candidate_dx11" or witness.get("dex") != dex:
                continue
            receipt = Path(witness["receipt"]).resolve()
            if not receipt.is_relative_to(location.parent.resolve()) or not receipt.exists():
                continue
            drawn = load(receipt).get("visible_graph_programs", [])
            if not isinstance(drawn, list) or not all(isinstance(m, str) for m in drawn):
                raise ValueError(f"unrecognised draw receipt {receipt}")
            seen = wanted & {(dex,m) for m in drawn}
            absent.update(wanted - seen)
            added.update(seen - confirmed)
            counted.update(seen)
        confirmed.update(counted)
        stages[family] = dict(planned=len(planned), drawn=len(counted),
                              newly_counted=len(added), missing_from_draw=sorted(absent))
    by_dex = collections.Counter(d for d,_ in confirmed)
    remainder = collections.Counter(v for k,v in blockers.items() if k not in confirmed)
    return dict(models=len(rows), corpus=audit["stats"]["materials"],
                baseline=base, drawn_gains=len(confirmed), supported=base+len(confirmed),
                complete_material_graphs=[
                    d for d,q in sorted(rows.items())
                    if q["supported_subgraphs"]+by_dex[d]==q["assigned"]],
                species_with_gains=len(by_dex), confirmed=sorted(confirmed),
                stages=stages, pending_by_baseline_reason=dict(remainder.most_common()),
                visual_approval="Not assessed by this reconciliation.")

if __name__ == "__main__":
    print(json.dumps(reconcile(Path(sys.argv[1])), indent=2))
