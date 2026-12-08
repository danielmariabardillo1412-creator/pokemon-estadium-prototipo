"""Run only Eye 7 samples and the Metapod BodySpc control; preserve Caterpie receipts."""
import json, tempfile, os, re, sys, subprocess
from pathlib import Path
import numpy as np
from predict_eye07 import C,P,PREV,TARGETS,CONTROLS,SHA,READ,err,round_rgba,prediction
sys.path.insert(0,str(PREV))
import run06 as r
LABEL="2_0"
TARGET={**TARGETS,CONTROLS["011"]:947}
XY=list(dict.fromkeys((x,y) for x,y,m in TARGET))
FIELDS=("id","uv","derivatives","sample_before_manual_decode","sample_decoded","material_base","fragment_depth_lod_uv1")

def key(q):return q["x"],q["y"],q["sample"]
def prepare():
    r.guard_pins()
    bridge=Path(os.environ["TEMP"])/"StadiumS-Bridge-Public-20261207"
    manifest=bridge/"BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_06/MANIFEST.json"
    files=READ(manifest)["files"]
    for p,meta in files.items():
        assert SHA(bridge/p)==meta["sha256"]
    h=READ(PREV/"Host/Pin.json");root=PREV/"Host"
    for p,k in (("audit.exe","exe"),("source.cpp","source")):assert SHA(root/p)==h[k]
    assert SHA(PREV/"same_draw06.hpp")==h["header"]
    base=READ(PREV/"Build011/Pin.json"); cand=READ(C/"BuildEyeB/Pin.json")
    assert SHA(PREV/"Build011/audit.dll")==base["dll"]==cand["baseline_dll"]
    for p,k in (("native_audit.cpp","source"),("bio_shader.hpp","shader")):assert SHA(PREV/"Build011"/p)==base[k]
    for f in ("audit.dll","native_audit.cpp","bio_maps.hpp","bio_shader.hpp"):assert SHA(C/"BuildEyeB"/f)==cand[f]
    return root/"audit.exe",h,base,cand

def run(route,trace,rep,exe):
    folder=C/f"R{route}-{rep}-{'trace' if trace else 'plain'}"
    if (folder/"Measure.json").exists():return READ(folder/"Measure.json")
    baseline=READ(r.OLD/r.NAMES[11]/"FitDrawEvidence.json")
    glb,source,_=r.local_asset(11,baseline)
    known=next(x for x in r.base if x["species"]=="011" and x["rep"]==rep)
    prev=r.a.old/"011/Build011"
    assert SHA(glb)==known["pins"]["scene"]["glb"] and SHA(source)==known["pins"]["scene"]["blender"]
    guard=r.a.ready()
    env=r.a.v.stage(folder,[dict(dex=11,path=str(glb),sha256=SHA(glb),clip={})]);env.pop("PORT_HD_IRIS_AUDIT",None)
    env.pop("PORT_QA06_TRACE",None)
    i=folder/"indices";i.mkdir()
    fit=baseline["fit"]
    env.update(PORT_HD_ROUTE_B_BIND_WITNESS="1",PORT_HD_QA_DRAW_WITNESS="1",PORT_HD_QA_FRAME_FIT=" ".join(map(str,[11,fit["model_scale"],*fit["model_translation"]])),PORT_HD_BIOCHAO_MAPS=str(prev/"raw"),PORT_HD_BIOCHAO_VISIBILITY="offline",PORT_HD_QA_DEPTH_TIES="last",PORT_HD_QA_CLONE="original",PORT_HD_QA_CLONE_OUT=str(i),PORT_QA05_COLOR_SRV="1")
    if trace:env["PORT_QA06_TRACE"]="1"
    dll=(PREV/"Build011" if route=="A" else C/"BuildEyeB")/"audit.dll"
    (folder/"shared.plan").write_text(f"{LABEL} 11 0 0 0 0 0 135 0 0 0 0\n")
    (folder/"points.txt").write_text("".join(f"{x} {y}\n" for x,y in XY))
    with (folder/"scene.log").open("xb") as f:
        subprocess.run([str(exe),str(folder),str(dll),"hidden"],env=env,cwd=folder,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=r.old.flags)
    log=(folder/"scene.log").read_text()
    def canon(prefix):return [re.sub(r"\b(tick|stamp|epoch)=\d+","",line) for line in log.splitlines() if line.startswith(prefix)]
    for head,expected in known["states"].items():
        if head=="[qa-state]" and route=="B":expected=[e.replace(" encode=1 29,"," encode=1 28,") if "primitive=1 " in e else e for e in expected]
        assert canon(head)==expected,(head,canon(head),expected)
    assert log.count("[qa06] focal planes read pre-resolve")==1
    data=folder/(LABEL+".probe")
    v=np.fromfile(data,dtype="<f4").reshape(len(XY),4,9 if trace else 2,4)
    previous=READ(PREV/f"011-MRT-{rep}/Result.json")
    saved={key(q):q for q in previous["records"] if key(q) in TARGET}
    rows=[]
    for (x,y,s),prim in TARGET.items():
        row=v[XY.index((x,y)),s];old=saved[x,y,s]
        z,ox,oy,idx=map(float,row[1])
        q=dict(x=x,y=y,sample=s,RT0=[round(float(t)*255) for t in row[0]],RT0_load_fp32=list(map(float,row[0])),D32=z,offset=[ox,oy])
        assert z==old["depth"] and q["offset"]==old["offset"] and int(idx)==s
        if route=="A" or (x,y,s)==CONTROLS["011"]:assert q["RT0"]==old["rgba"]
        if trace:
            side={n:[(float(v) if np.isfinite(v) else None) for v in m] for n,m in zip(FIELDS,row[2:])}
            for k in ("id","uv","derivatives","fragment_depth_lod_uv1"):assert side[k]==old["side"][k],(route,rep,(x,y,s),k,side[k],old["side"][k])
            assert int(side["id"][0])==prim
            q["telemetry"]=side
        rows.append(q)
    result=dict(route=route,trace=trace,rep=rep,guard_RAM_KiB_VRAM_MiB_GPU_pct=guard,probe_sha256=SHA(data),log_sha256=SHA(folder/"scene.log"),states={k:canon(k) for k in known["states"]},texture=canon("[qa06-srv]"),results=rows)
    (folder/"Measure.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

def main():
    exe,host,base,candidate=prepare()
    runs=[]
    for i in range(3):
        for route,trace in ([("A",True),("B",False),("B",True)] if i%2==0 else [("B",True),("B",False),("A",True)]):
            print(route,i,trace,flush=True)
            runs.append(run(route,trace,i,exe))
    initial=prediction()
    expected={tuple(q["sample"]):q["blender_at_GPU_UV"] for q in initial["results"]}
    a={r["rep"]:r for r in runs if r["route"]=="A"}
    b={r["rep"]:r for r in runs if r["route"]=="B" and r["trace"]}
    control_b={r["rep"]:r for r in runs if r["route"]=="B" and not r["trace"]}
    checks=[]
    for i in range(3):
        A,B,B0=[{key(q):q for q in r["results"]} for r in (a[i],b[i],control_b[i])]
        for k in TARGET:
            for field in ("D32","RT0","RT0_load_fp32","offset"):assert B[k][field]==B0[k][field],(i,k,field)
            if k not in expected:
                assert A[k]==B[k] # the separate BodySpc route did not change.
                continue
            e=expected[k];q=dict(rep=i,point=k)
            for tag,v in ("A",A[k]),("B",B[k]):
                d=err(v["telemetry"]["material_base"],e["Base"])
                pix=err(v["RT0"],e["RT0"])
                q[tag]=dict(Base_delta_FP32=d,RT0_delta_bytes=pix,pass_Base=max(d)<=1/255,pass_RT0=max(pix)<=1)
            checks.append(q)
    cat=[]
    for i in range(3):
        hist=READ(PREV/f"010-MRT-{i}/Result.json")
        q=next(r for r in hist["records"] if key(r)==CONTROLS["010"])
        assert q["neutral"] and int(q["side"]["id"][0])==23
        cat.append(dict(rep=i,provenance="pinned Adenda06 Caterpie control; not rerun or subject to Eye patch",sample=q,old_log_sha=hist["pins"]["log_sha"]))
    prepare()
    out=dict(status="PASS" if all(x["B"]["pass_Base"] and x["B"]["pass_RT0"] for x in checks) else "FAIL", criterion=dict(Base_linear_absolute=1/255,RT0_bytes_absolute=1),result=checks,runs=runs,caterpie_control_pinned=cat,pins=dict(host=host,baseline=base,candidate=candidate))
    (C/"LineB-GPU.json").write_text(json.dumps(out,indent=2)+"\n")
    print(out["status"],max(max(q["B"]["Base_delta_FP32"]) for q in checks),max(max(q["B"]["RT0_delta_bytes"]) for q in checks))

if __name__=="__main__":main()
