"""Isolated Route B draw witness + deterministic fitted-viewport smoke test."""
import argparse
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
from types import SimpleNamespace


def read(p):
    return json.loads(p.read_bytes())


def fit(witness, log):
    match=re.findall(r"stock_origin=([^ ]+) stock_scale=([^ ]+) matrix=(.+)$",
                     log.read_text(encoding="utf-8-sig"),re.M)
    if len(match)!=1:
        raise ValueError("need exactly one logged renderer normalization")
    origin=[float(x) for x in match[0][0].split(",")]
    units=float(match[0][1])
    points=[(x,z,-y) for o in witness["objects"].values() for x,y,z in o["original"]["world"]]
    center=[(min(q)+max(q))/2 for q in zip(*points)]
    radius=max(math.dist(p,center) for p in points)
    if not math.isfinite(radius) or radius<=0 or not math.isfinite(units) or units<=0:
        raise ValueError("invalid scope bounds")
    effective=1150/radius
    translation=[k-effective*(c-o) for k,c,o in zip((0,930,0),center,origin,strict=True)]
    return dict(model_scale=effective/units,model_translation=translation,center=center,
                radius=radius,renderer_origin=origin,renderer_units=units,points=len(points))


def instrument(s):
    anchor="            else c->Draw(p.count,0);"
    if s.count(anchor)!=1:
        raise ValueError("unexpected draw implementation")
    return s.replace(anchor,anchor+r'''
            if (std::getenv("PORT_HD_QA_DRAW_WITNESS"))
                std::fprintf(stderr,
                    "[qa-draw] dex=%u tick=%llu node=%zu mesh=%zu primitive=%zu material=%zu program=%u count=%u indexed=%u\n",
                    dex, static_cast<unsigned long long>(tick), p.sourceOccurrence.node,
                    p.sourceOccurrence.mesh, p.sourceOccurrence.prim, p.sourceOccurrence.material,
                    gpu.auxPad1, p.count, p.ib ? 1u : 0u);''')


PAT=re.compile(r"^\[qa-draw\] dex=(\d+) tick=(\d+) node=(\d+) mesh=(\d+) primitive=(\d+)"
               r" material=(\d+) program=(\d+) count=(\d+) indexed=([01])$",re.M)


def draw_rows(loc,dex,asset,programs):
    labels="dex tick node mesh primitive material program count indexed".split()
    output=[]
    for raw in PAT.findall(loc.read_text(encoding="utf-8-sig",errors="strict")):
        row=dict(zip(labels,map(int,raw),strict=True))
        if row["dex"]!=dex or not row["count"]:
            raise ValueError("invalid draw row")
        node=asset["nodes"][row["node"]]
        primitive=asset["meshes"][row["mesh"]]["primitives"][row["primitive"]]
        if node["mesh"]!=row["mesh"] or primitive["material"]!=row["material"]:
            raise ValueError("draw provenance disagrees with GLB")
        name=asset["materials"][row["material"]]["name"]
        if row["program"] and programs.get(name)!=row["program"]:
            raise ValueError("draw program disagrees with DLL")
        row["material_name"]=name
        output.append(row)
    if not output:
        raise ValueError("no per-primitive draw records")
    return output


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("harness","asset_receipt","graph_receipt","historical_log","source_witness","host","out"):
        p.add_argument(n,type=Path)
    p.add_argument("--build-only",action="store_true")
    p.add_argument("--reuse-build",type=Path)
    a=p.parse_args()
    spec=importlib.util.spec_from_file_location("harness",a.harness)
    h=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    asset=read(a.asset_receipt)
    witness=read(a.source_witness)
    if (asset["source_sha256"]!=witness["source_sha"] or
        h.sha(Path(asset["source"]))!=witness["source_sha"]):
        raise ValueError("source witness hash mismatch")
    host_build=read(a.host.with_name("Build.json"))
    host_sha=h.sha(a.host)
    if host_build["exe_sha"]!=host_sha:
        raise ValueError("isolated host hash mismatch")
    params=fit(witness,a.historical_log)
    dex=int(asset["dex"])
    os.environ["PORT_HD_QA_DRAW_WITNESS"]="1"
    os.environ["PORT_HD_QA_FRAME_FIT"]=" ".join(map(str,
        [dex,params["model_scale"],*params["model_translation"]]))
    old_stage=h.v.stage
    def stage_with_diagnostic_flags(*args,**kw):
        env=old_stage(*args,**kw)
        for key in ("PORT_HD_QA_DRAW_WITNESS","PORT_HD_QA_FRAME_FIT"):
            env[key]=os.environ[key]
        return env
    h.v.stage=stage_with_diagnostic_flags
    old=h.build
    def build_or_reuse(metadata,shade,probe,**kw):
        if not a.reuse_build:
            return old(metadata,shade,probe,**kw,experimental_transform=instrument)
        prior=a.reuse_build.resolve()
        b=read(prior/"RouteB_Build.json")
        prev=read(prior/"FitDrawEvidence.json")
        if (prev["scope"]!="build only" or prev["fit"]!=params or prev["host_sha256"]!=host_sha or
            b["geometry_sha"]!=asset["glb"]["sha256"] or b["generated_shader_sha"]!=h.sha(shade) or
            b["texture_contract_sha"]!=h.sha(metadata) or b["sidecar_sha"]!=h.sha(kw["maps"]/"MaterialSidecar.json")
            or h.sha(probe)!=h.sha(prior/"Probe.hlsl") or
            h.sha(prior/"native_biochao_b.cpp")!=b["render_source_sha"] or
            h.sha(prior/"lib_biochao_b.dll")!=b["dll_sha"]):
            raise ValueError("isolated build does not match test configuration")
        src=(prior/"native_biochao_b.cpp").read_text(encoding="utf-8-sig")
        if src.count("[qa-draw]")!=1:
            raise ValueError("build lacks trace candidate")
        for filename in ("native_biochao_b.cpp","lib_biochao_b.dll","bio_shader.hpp","bio_maps.hpp"):
            shutil.copyfile(prior/filename,a.out/filename)
        shutil.copytree(prior/"raw",a.out/"raw")
        (a.out/"RouteB_Build.json").write_text(json.dumps(dict(b,dll=str(a.out/"lib_biochao_b.dll")),indent=2))
    h.build=build_or_reuse
    h.run(SimpleNamespace(source_receipt=a.asset_receipt,graph_receipt=a.graph_receipt,
        shader=a.graph_receipt.with_name("BiochaoMaterial.hlsli"),
        maps=a.asset_receipt.parent,out=a.out,host=a.host,
        bind_pose=True,allow_blank_diagnostic=False,require_complete=True,build_only=a.build_only))
    dll_build=read(a.out/"RouteB_Build.json")
    dll_sha=h.sha(a.out/"lib_biochao_b.dll")
    if dll_sha!=dll_build["dll_sha"] or h.sha(a.host)!=host_sha:
        raise ValueError("artifact hash changed")
    result=dict(dex=dex,host_sha256=host_sha,dll_sha256=dll_sha,source_sha256=witness["source_sha"],
                geometry_sha256=asset["glb"]["sha256"],fit=params,
                scope="build only" if a.build_only else "fitted carrier A/B; not Blender pixel parity")
    if not a.build_only:
        blob=Path(asset["glb_path"]).read_bytes()
        doc=json.loads(blob[20:20+int.from_bytes(blob[12:16],"little")])
        r=read(a.out/"DX11Receipt.json")
        for side in "AB":
            loc=a.out/side/"scene.log"
            draws=draw_rows(loc,dex,doc,dll_build["materials"])
            if len({q["tick"] for q in draws})!=len(r[side]["frames"]):
                raise ValueError("draw witness does not cover every capture frame")
            result[side]=dict(draws=draws,log_sha256=h.sha(loc),frames=r[side]["frames"],
               png_sha256={f["label"]:h.sha(a.out/side/(f["label"]+".png")) for f in r[side]["frames"]})
        if {q["material_name"] for q in result["B"]["draws"] if q["program"]}!=set(dll_build["materials"]):
            raise ValueError("B did not submit all material programs")
    (a.out/"FitDrawEvidence.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
