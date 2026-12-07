from pathlib import Path
import json,os,subprocess,sys
W=Path(__file__).parent
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
def read(p):return json.loads(p.read_bytes())
def main(v):
    off=read(W/"FixtureEvidence.json")["gpu"]["reported_offsets"]
    if v=="fixture":
        p=dict(kind=v,offsets=off);before=[];d="fixture"
    else:
        d=f"{int(v):03}"; names={10:"010_FittedGPU",11:"011_FittedGPU",98:"KrabbyGPU_FitFlags"}
        old=B.parent/"Stadium03C-0002/C"/names[int(v)]
        cams=[read(old/f"{i}_0-Camera.json") for i in range(4)]
        p=dict(kind="model",offsets=off,source=cams[0]["source"],source_sha256=cams[0]["source_sha256"],
            visibility=cams[0]["source_visibility"],views=[dict(label=c["label"],eye=c["eye_gltf"],look=c["look_direction_gltf"],clip=c["clip"]) for c in cams])
        before=[p["source"]]
    plan=W/f"RefPlan-{d}.json";plan.write_text(json.dumps(p))
    blender=Path(r"C:\Program Files\Blender Foundation\blender.exe")
    with (W/f"Ref-{d}.log").open("xb") as f:
        subprocess.run([str(blender),"-b","--factory-startup","--disable-autoexec","--threads","1",*before,
             "--python-exit-code","17","--python",str(W/"blender_samples_0004.py"),"--",str(plan),str(W/f"Ref-{d}")],
             stdout=f,stderr=subprocess.STDOUT,check=True,timeout=420,
             creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    print("reference complete:",d,flush=True)
if __name__=="__main__":main(sys.argv[1])
