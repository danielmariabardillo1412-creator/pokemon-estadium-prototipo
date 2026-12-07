"""Run matched Blender references without saving or modifying any original."""
import glob, json, os, subprocess, sys
from pathlib import Path
from instrument_0003 import *

def render(dex,mode,bundle=WORK):
    if mode not in ("geometry","coverage","coverage_narrow","id_narrow","uv_narrow"):raise ValueError("pass")
    baseline=OLD/NAMES[dex]
    inputs=read(bundle/f"{dex:03}-coverage/Receipt.json")
    out=bundle/f"{dex:03}-Blender-{mode}"
    out.mkdir()
    engine=Path(r"C:\Program Files\Blender Foundation\blender.exe")
    if not engine.exists():
        choices=list(Path(r"C:\Program Files\Blender Foundation").glob("Blender 5.1*/blender.exe"))
        if len(choices)!=1:raise ValueError(f"unverified Blender candidates: {choices}")
        engine=choices[0]
    for v in inputs["views"]:
        label=v["label"]
        q=read(baseline/f"{label}-Camera.json")
        source=Path(q["source"])
        if sha(source)!=q["source_sha256"]:raise ValueError("reference changed")
        q.update(audit_pass=mode,audit_tick=v["tick"],audit_yaw=v["yaw"],audit_programs=inputs["pins"]["programs"])
        contract=out/f"{label}-Camera.json";contract.write_text(json.dumps(q))
        image_ext="exr" if mode=="uv_narrow" else "png"
        with (out/f"{label}.log").open("xb") as f:
            subprocess.run([str(engine),"-b","--factory-startup","--disable-autoexec","--threads","1",q["source"],
               "--python-exit-code","17","--python",str(WORK/("BlenderOverlay-Narrow.py" if mode in ("coverage_narrow","id_narrow","uv_narrow") else "BlenderOverlay.py")),"--",str(contract),str(out/f"{label}.{image_ext}")],
               cwd=out,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=140,
               creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        receipt=read(out/f"{label}.json")
        if sha(source)!=q["source_sha256"] or sha(out/f"{label}.{image_ext}")!=receipt["image_sha256"] or sha(contract)!=receipt["contract_sha256"]:
            raise ValueError("reference hash join")
        print(f"{dex:03} reference {mode} {label}",flush=True)

if __name__=="__main__":render(int(sys.argv[1]),sys.argv[2])
