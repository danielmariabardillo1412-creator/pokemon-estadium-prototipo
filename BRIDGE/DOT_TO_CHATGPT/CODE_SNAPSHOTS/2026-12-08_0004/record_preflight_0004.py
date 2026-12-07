from verify_fixture_0004 import *
import os,subprocess
B=Path(os.environ["TEMP"])/"Stadium03C-0003"
def run(*a):return subprocess.check_output(a,text=True).strip()
project="F:/StadionLab/StadiumHD_Renderer_004"
exe=Path("F:/pokemon estadium/stadion.exe")
baseline=json.loads((W/"Baseline.json").read_bytes())
if sha(exe)!=baseline["protected_exe"]:raise ValueError("primary executable changed")
q=dict(project=project,branch=run("git","-C",project,"branch","--show-current"),
       commit=run("git","-C",project,"rev-parse","HEAD"),git_status=run("git","-C",project,"status","--short").splitlines(),
       active_executable_before=baseline["protected_exe"],active_executable_after=sha(exe),
       gpu=run("nvidia-smi","--query-gpu=name,driver_version","--format=csv,noheader"),
       free_ram_preflight_KiB=2306888,vram_preflight_free_MiB=4001,initial_gpu_percent=14,
       preflight_process_names=["opencode","opencode-cli"],
       phase_storage="F:/Stadium03C-0004; redirected only new 0004 artifacts after C: ran out of capacity")
(W/"Preflight.json").write_text(json.dumps(q,indent=2)+"\n")
rows=[]
for i in range(4):
    name=f"{i}_0.rgba"
    a=np.fromfile(B/"010-coverage"/name,dtype="u1")
    cases={}
    for tag in ("AB/010-coverage","010-coverage-SrvBind-Rejected","010-coverage-CrossRun-Rejected","010-coverage"):
        p=W/tag/name
        d=np.abs(np.fromfile(p,dtype="u1").astype(np.int16)-a.astype(np.int16))
        cases[tag]=dict(different_bytes=int(np.count_nonzero(d)),max_absolute=int(d.max()),sha256=sha(p))
    rows.append(dict(label=f"{i}_0",historical=sha(B/"010-coverage"/name),cases=cases))
(W/"CrossRun.json").write_text(json.dumps(rows,indent=2)+"\n")
print(q)
