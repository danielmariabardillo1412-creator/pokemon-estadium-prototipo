"""Audit historical Route B evidence. No capture, build, or asset writes."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

FAMILIES = ("UV_Mix", "UV_World_Mix")
HEX = re.compile(r"[a-f0-9]{64}")


class Invalid(ValueError):
    def __init__(self, state, reason):
        super().__init__(reason)
        self.state = state


def require(test, state, reason):
    if not test:
        raise Invalid(state, reason)


def digest(path):
    with path.open("rb") as f:
        from hashlib import file_digest
        return file_digest(f, "sha256").hexdigest()


def read(path, state="invalid_receipt_json"):
    try:
        val = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        raise Invalid(state, type(e).__name__) from e
    require(isinstance(val, dict), state, "expected object")
    return val


def scoped(parent, value):
    require(isinstance(value, str) and value and not any(
        p == ".." for p in re.split(r"[/\\]", value)), "receipt_path_rejected", "unsafe path")
    try:
        p = (parent / value).resolve()
    except (OSError, ValueError, RuntimeError) as e:
        raise Invalid("receipt_path_rejected", "unresolvable path") from e
    require(p.is_relative_to(parent.resolve()) and p != parent.resolve(),
            "receipt_path_rejected", "outside authorized directory")
    return p


def check_hash(path, expected, label):
    require(isinstance(expected, str) and HEX.fullmatch(expected) and
            path.resolve().is_relative_to(path.parent.resolve()) and
            path.is_file() and digest(path) == expected,
            "receipt_identity_mismatch", label + " hash unavailable or different")


def text_set(v, label):
    require(isinstance(v, list) and all(isinstance(x, str) and x for x in v)
            and len(set(v)) == len(v), "invalid_receipt_json", label)
    return set(v)


def frame_info(r, dex):
    info = {}
    for key in ("A", "B"):
        side = r.get(key)
        require(isinstance(side, dict) and isinstance(side.get("frames"), list) and
                bool(side["frames"]), "invalid_receipt_json", "missing frame data " + key)
        frames = side["frames"]
        info[key] = {}
        for f in frames:
            require(isinstance(f, dict) and isinstance(f.get("label"), str)
                    and str(f.get("foreground", "")).isdigit()
                    and str(f.get("dex0")) == str(dex)
                    and f["label"] not in info[key],
                    "invalid_receipt_json", "bad frame " + key)
            info[key][f["label"]] = int(f["foreground"])
    require(info["A"].keys() == info["B"].keys(), "invalid_frame_or_capture",
            "A/B frame labels differ")
    require(all(any(count > 200 for count in frames.values()) for frames in info.values()),
            "invalid_frame_or_capture", "at least one side has no non-empty frames")
    return info


def evidence(stage, job, models):
    dex = job["dex"]
    loc = stage / f"{dex:03}"
    wp = loc / "Witness.json"
    provenance = {}
    require(wp.is_file(), "missing_witness", "no Witness.json")
    provenance["witness_sha256"] = digest(wp)
    w = read(wp, "invalid_witness_json")
    require(type(w.get("dex")) is int and isinstance(w.get("status"), str),
            "invalid_witness_json", "expected integer dex and text status")
    require(w["dex"] == dex, "witness_dex_mismatch", "dex differs from queue")
    if w["status"] == "error":
        reason = str(w.get("reason", ""))
        note = reason
        if "; " in reason:
            tail = reason.split("; ", 1)[1]
            if tail.endswith(".log"):
                log = scoped(loc, tail)
                if log.is_file():
                    note = log.read_text(encoding="utf-8-sig", errors="replace")
        hit = re.search(r"incomplete ([AB]): (\d+); blank=(\[.+\])", note)
        if hit:
            raise Invalid("invalid_frame_or_capture",
                          f"{hit[1]} exited {hit[2]}; blank views {hit[3]}")
    require(w["status"] == "candidate_dx11", "wrong_witness_status", w["status"])
    p = scoped(loc, w.get("receipt"))
    require(p.is_file(), "missing_receipt", "linked receipt not found")
    r = read(p)
    provenance.update(receipt=str(p.relative_to(stage)), receipt_sha256=digest(p),
                      receipt_bytes=p.stat().st_size)
    if "receipt_sha256" in w:
        check_hash(p, w["receipt_sha256"], "draw receipt")
    if "receipt_bytes" in w:
        require(type(w["receipt_bytes"]) is int and w["receipt_bytes"] == p.stat().st_size,
                "receipt_identity_mismatch", "draw receipt size")
    require(type(r.get("dex")) in (str, int) and str(r["dex"]) == str(dex),
            "receipt_identity_mismatch", "receipt dex")
    listed = text_set(r.get("visible_graph_programs"), "visible_graph_programs")
    info = frame_info(r, dex)
    folder = scoped(models / f"{dex:03}", job.get("folder"))
    asset = read(folder / "Asset.json")
    b = read(p.parent / "RouteB_Build.json")
    graph = read(loc / "MaterialGraphReceipt.json")
    geometry = r.get("geometry_sha")
    require(isinstance(asset.get("glb"), dict) and str(asset.get("dex")) == str(dex) and
            asset.get("source_sha256") == graph.get("source_sha256") and
            isinstance(graph.get("source_sha256"), str) and HEX.fullmatch(graph["source_sha256"]) and
            geometry == asset["glb"].get("sha256") == b.get("geometry_sha") == graph.get("glb_sha256"),
            "receipt_identity_mismatch", "queue GLB/source does not agree with build and graph")
    original_materials = asset["glb"].get("materials")
    require(isinstance(original_materials, list) and
            all(isinstance(m, dict) and isinstance(m.get("name"), str) for m in original_materials)
            and set(job["gains"]) <= {m["name"] for m in original_materials},
            "receipt_identity_mismatch", "queue material missing from carrier inventory")
    check_hash(folder / "Asset.glb", geometry, "GLB")
    check_hash(folder / "MaterialSidecar.json", b.get("sidecar_sha"), "sidecar")
    require(b["sidecar_sha"] == graph.get("sidecar_sha256") and
            b.get("generated_shader_sha") == graph.get("hlsl_sha256"),
            "receipt_identity_mismatch", "sidecar or shader graph mismatch")
    check_hash(loc / "BiochaoMaterial.hlsli", b.get("generated_shader_sha"), "shader")
    check_hash(p.parent / "native_biochao_b.cpp", b.get("render_source_sha"), "renderer source")
    check_hash(p.parent / "TextureBindings.json", b.get("texture_contract_sha"), "bindings")
    check_hash(scoped(p.parent, b.get("dll")), b.get("dll_sha"), "DLL")
    bindings = b.get("materials")
    require(isinstance(bindings, dict) and all(type(v) is int and v > 0 for v in bindings.values())
            and len(set(bindings.values())) == len(bindings) and set(bindings) == listed
            and isinstance(graph.get("compiled"), dict) and listed <= set(graph["compiled"]),
            "receipt_identity_mismatch", "receipt material list differs from build/graph")
    log = scoped(p.parent, "B/scene.log")
    require(log.is_file(), "missing_runtime_binding_log", "candidate runtime log absent")
    observed = re.findall(r"^\[biochao-graph\] material=(.+) program=(\d+)$",
                          log.read_text(encoding="utf-8-sig", errors="replace"), re.MULTILINE)
    require(all(bindings.get(m) == int(i) for m, i in observed),
            "receipt_identity_mismatch", "candidate runtime binding differs from build")
    runtime = {m for m, _ in observed}
    provenance.update(carrier_sha256=geometry, source_sha256=graph["source_sha256"],
                      dll_sha256=b["dll_sha"], graph_shader_sha256=graph["hlsl_sha256"],
                      renderer_source_sha256=b["render_source_sha"], runtime_log_sha256=digest(log),
                      foreground=info, runtime_material_bindings=sorted(runtime),
                      host_sha256=None, draw_trace_per_material=False)
    return listed, runtime, provenance


def reconcile(root, models):
    audit = read(root / "Audit.json")
    blockers = {(q["dex"], q["material"]): group["reason"]
                for group in audit["unsupported"] for q in group["items"]}
    base = audit["stats"]["supported_subgraphs"]
    corpus = audit["stats"]["materials"]
    require(base + len(blockers) == corpus, "unclassified_error", "baseline accounting mismatch")
    records, stages, canonical, proven = [], {}, {}, defaultdict(list)
    for family in FAMILIES:
        stage = root / family
        jobs = read(stage / "Queue.json")["jobs"]
        pairs, freq, stage_rows = defaultdict(list), Counter(), []
        for i, job in enumerate(jobs):
            dex = job["dex"]
            wanted = text_set(job.get("gains"), "queue gains")
            require(type(dex) is int and 1 <= dex <= 1025, "unclassified_error", "bad queue dex")
            row = dict(family=family, queue_index=i, dex=dex, pairs=[])
            key = (family, dex, str(job.get("folder")), tuple(sorted(wanted)))
            retained = stage / f"{dex:03}-retained.json"
            origin = None
            try:
                if key in canonical:
                    status, reason = "duplicate_queue_entry", f"canonical queue index {canonical[key]}"
                elif not wanted:
                    status, reason = "not_applicable", "no new baseline materials"
                elif retained.is_file():
                    q = read(retained, "invalid_witness_json")
                    source = root / FAMILIES[0]
                    require(family != FAMILIES[0] and q.get("dex") == dex and
                            scoped(source, q.get("receipt")) ==
                            (source / f"{dex:03}" / "Witness.json").resolve(),
                            "receipt_identity_mismatch", "wrong retained origin")
                    _, bound, origin = evidence(source, job, models)
                    require(wanted <= bound, "receipt_identity_mismatch", "retained program absent")
                    status, reason = "reused_receipt", "linked to original hashed program/runtime; no separately emitted WorldMix shader to prove equivalence"
                else:
                    listed, bound, origin = evidence(stage, job, models)
                    status, reason = "valid_program_receipt", "hashed build and runtime setup; no per-material DrawIndexed trace"
            except Invalid as e:
                status, reason = e.state, str(e)
            canonical.setdefault(key, i)
            row.update(status=status, reason=reason, evidence=origin)
            freq[status] += 1
            for m in sorted(wanted):
                pair = (dex, m)
                state, why = status, reason
                if pair not in blockers:
                    state, why = "not_applicable", "not a baseline blocker"
                elif status == "valid_program_receipt":
                    if m in bound:
                        state = "runtime_binding_confirmed"
                    elif m in listed:
                        state, why = "binding_not_observed", "configured in build, absent from runtime log"
                    else:
                        state, why = "valid_receipt_not_drawn", "expected material absent from configured program list"
                if state in ("runtime_binding_confirmed", "reused_receipt"):
                    proven[pair].append((origin["carrier_sha256"], origin["source_sha256"],
                                         origin["graph_shader_sha256"], family, i))
                row["pairs"].append(dict(material=m, status=state, reason=why))
                pairs[pair].append(dict(queue_index=i, status=state, reason=why))
            stage_rows.append(row)
        stages[family] = dict(queue_entries=len(jobs), planned_occurrences=sum(map(len, pairs.values())),
                              unique_pairs=len(pairs), job_statuses=dict(freq), pairs=pairs)
        records.extend(stage_rows)
    conflicting = {p for p, vs in proven.items() if len({v[:3] for v in vs}) > 1}
    unique = set().union(*(s["pairs"].keys() for s in stages.values()))
    overall = []
    successful = set()
    for d, m in sorted(unique):
        pair = (d, m)
        trace = [dict(family=f, **v) for f, stage in stages.items() for v in stage["pairs"].get(pair, [])]
        states = {v["status"] for v in trace}
        final = ("conflicting_receipts" if pair in conflicting else
                 "runtime_binding_confirmed" if "runtime_binding_confirmed" in states else
                 "reused_receipt" if "reused_receipt" in states else
                 next(iter(states)) if len(states) == 1 else "multiple_insufficient_evidence_states")
        if final in ("runtime_binding_confirmed", "reused_receipt"):
            successful.add(pair)
        overall.append(dict(dex=d, material=m, status=final, provenance=trace))
    for stage in stages.values():
        ps = stage.pop("pairs")
        ordered = []
        for (d, m), v in sorted(ps.items()):
            states = {x["status"] for x in v} - {"duplicate_queue_entry"}
            status = ("conflicting_receipts" if (d, m) in conflicting else
                      next(iter(states)) if len(states) == 1 else "multiple_insufficient_evidence_states")
            ordered.append(dict(dex=d, material=m, status=status, occurrences=v))
        stage["pairs"] = ordered
        stage["pair_statuses"] = dict(Counter(x["status"] for x in ordered))
    return dict(corpus=corpus, baseline_historical=base,
                baseline_plus_runtime_binding_candidates=base + len(successful),
                gains_with_runtime_binding=len(successful), draw_certified_per_material=0,
                newly_visual_approved=0, unique_pairs=len(unique),
                species_with_binding_gains=len({d for d, _ in successful}),
                pair_statuses=dict(Counter(x["status"] for x in overall)),
                by_species=summarize(overall, "dex"), by_material=summarize(overall, "material"),
                stages=stages, overall=overall, jobs=records,
                limits=["Historical visible_graph_programs is a configuration list, not a draw trace.",
                        "Runtime material log records setup before submission, not actual per-material draw.",
                        "Historical host hash was not linked by the receipt. No host inference performed."])


def summarize(rows, key):
    groups = defaultdict(Counter)
    for row in rows:
        groups[str(row[key])][row["status"]] += 1
    return {k: dict(v) for k, v in groups.items()}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("audit_root", type=Path)
    p.add_argument("model_inventory", type=Path)
    args = p.parse_args()
    print(json.dumps(reconcile(args.audit_root.resolve(), args.model_inventory.resolve()),
                     ensure_ascii=True, indent=2))
