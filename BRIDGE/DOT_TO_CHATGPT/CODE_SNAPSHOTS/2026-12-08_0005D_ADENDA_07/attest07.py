"""Verify final immutable dependencies, public receipt pins and summarize Line A."""
import json,os,sys,subprocess,re,hashlib,datetime
from pathlib import Path
C=Path(__file__).parent
P=C.parent
H=P/"Stadium03C-0005D-Adenda06"
sys.path.insert(0,str(H))
import run06 as r
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def git(path,*a):return subprocess.check_output(["git","-C",str(path),*a],text=True).strip()
def newest():
 r.guard_pins()
 w=Path(os.environ["TEMP"])/"StadiumS-Bridge-Public-20261207"
 hashes={}
 for n in ("05","06"):
  m=w/f"BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_{n}/MANIFEST.json"
  entries=load(m)["files"]
  assert all(sha(w/p)==q["sha256"] for p,q in entries.items())
  hashes[n]=dict(manifest_sha=sha(m),listed_files=len(entries))
 h=load(H/"Host/Pin.json")
 for f,k in (("audit.exe","exe"),("source.cpp","source")):assert sha(H/"Host"/f)==h[k]
 assert sha(H/"same_draw06.hpp")==h["header"]
 atl={}
 for k in ("010","011"):
  d=H/f"Build{k}";pin=load(d/"Pin.json")
  for f,kp in (("native_audit.cpp","source"),("audit.dll","dll"),("bio_shader.hpp","shader")):assert sha(d/f)==pin[kp]
  p=P/"Stadium03C-0005D-Adenda02"/k/f"Build{k}"
  atl[k]=[]
  for n in sorted(set(re.findall(r'"([a-f0-9]{64})"',(p/"bio_maps.hpp").read_text()))):
   assert sha(p/"raw"/f"{n}.rgba")==n
   atl[k].append(n)
  for rep in range(3):
   old=load(H/f"{k}-MRT-{rep}/Result.json")
   label="3_0" if k=="010" else "2_0"
   assert sha(H/f"{k}-MRT-{rep}"/f"{label}.probe")==old["pins"]["record_sha"]
   assert sha(H/f"{k}-MRT-{rep}"/"scene.log")==old["pins"]["log_sha"]
 src=P/"StadionLab/StadiumHD_Renderer_004"
 return dict(available_before=dict(gpu_pct=36,vram_MiB=4051,free_ram_KiB=2549828,related_processes={"Godot_GUI":2,"OpenCode":2},waited_without_interrupting=True),
  guard=dict(min_RAM_KiB=2406400,min_VRAM_MiB=1400,max_GPU_pct_exclusive=35,per_trial_in_A_B_results=True),
  bridge_revision_at_start="fa5519209191ad52d455e547324e97c54e161b2c",manifest_checks=hashes,atlases_verified_sha256=atl,
  source_branch=git(src,"branch","--show-current"),source_HEAD=git(src,"rev-parse","HEAD"),source_tracked_changes=bool(git(src,"status","--porcelain","-uno")),source_untracked_lines=len(git(src,"status","--porcelain").splitlines()),
  production_exe_sha256=sha(r.a.production),color_contract=dict(format=28,samples=4,quality=0,width=900,height=650,bind=40),
  utc_now=datetime.datetime.now(datetime.timezone.utc).isoformat())
def summary():
 baseline=load(C/"A/A-Coverage.json")
 g=load(C/"A/A-GPU.json"); assert len(g)==6
 out={}
 for k in ("010","011"):
  reps=[z for z in g if z["species"]==k]; assert [v["rep"] for v in reps]==[0,1,2]
  assert all(v["actual_geometry"]==reps[0]["actual_geometry"] and v["same_rgba_depth_id_uv_all_four"]==reps[0]["same_rgba_depth_id_uv_all_four"] for v in reps)
  b=load(C/f"A/A-Blender-{k}.json"); pu=baseline[k]
  assert b["physical_xy"]==pu["physical_xy"]
  r0=reps[0]["same_rgba_depth_id_uv_all_four"][pu["sample"]]
  rows={}
  for d in reps[0]["actual_geometry"]:
   for t in d["focal_candidates"]:
    identifier=f"{d['material']}:{t['triangle_local']}"
    rows[identifier]=t
  if k=="010":
   assert rows["Body00:324"]["covers_unsnapped"] and not rows["Body00:324"]["covers_grid"]
   assert rows["Body00:327"]["covers_unsnapped"] and not rows["Body00:327"]["covers_grid"]
   assert rows["BodySpc:32"]["covers_grid"] and rows["BodySpc:32"]["d32_grid"]==r0["d32"]
   reason="Blender hits both near Body00 faces; both fail the same snapped edge. BodySpc32 is the nearest remaining model raster candidate and replay equals stored D32."
  else:
   assert rows["BodySpc:1900"]["covers_grid"] and not rows["BodySpc:2531"]["covers_unsnapped"] and rows["BodySpc:2531"]["covers_grid"]
   assert rows["BodySpc:2531"]["d32_grid"]<rows["BodySpc:1900"]["d32_grid"] and rows["BodySpc:1902"]["d32_grid"]==rows["BodySpc:2531"]["d32_grid"]
   reason="Snap admits a nearer overlapping surface (2531, also 1902 predicted); its actual same-draw identity is 2531. Exact GPU loser depth is not measured; a tie/order inference is not asserted as independently verified."
  out[k]=dict(classification="COVERAGE_EDGE_RULE",reason=reason,xy=pu["physical_xy"],gpu_focal=r0,blender_layers=b,depth_warning="Grid depth is CPU replay of measured post-VS coordinates. Only the winning D32 is hardware-observed.",triangles_by_material=rows)
 return out
if __name__=="__main__":
 (C/"Preflight.json").write_text(json.dumps(newest(),indent=2)+"\n")
 (C/"A/A-Attribution.json").write_text(json.dumps(summary(),indent=2)+"\n")
