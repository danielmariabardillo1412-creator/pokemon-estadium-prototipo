import json,sys,subprocess,os
from run_a04 import C,lut,ready,read_planes,sha,read
exe=C/"Fixture/audit.exe"
pin=read(C/"Fixture/Pin.json");assert sha(exe)==pin["host"]
a=[40,70,100,255];b=[140,170,200,255];c=[220,190,20,255];bg=[19,23,31,0]
def data(i,scene):
 if i==0:return [([10+30*s,20+40*s,30+50*s,255],.125+.125*s) for s in range(4)]
 return [(a,.5),(b,.5 if i==3 else .75),(b if i==3 and scene!="reverse" else a,.5),(bg,1.) if i==2 else (c,.25)]
def run(mode,scene,rep,adapter):
 out=C/f"Fixture-{adapter}-{scene}-{mode}-{rep}"
 if (out/"Result.json").exists():return read(out/"Result.json")
 res=ready();out.mkdir()
 with (out/"trace.log").open("xb") as h:
  subprocess.run([str(exe),"--fixture",str(out),mode,scene,adapter],env=dict(os.environ,PATH="F:/StadionLab/msys64/clang64/bin"+os.pathsep+os.environ["PATH"]),stdout=h,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
 rows=[]
 for i in range(4):
  exp=data(i,scene)
  series,final=read_planes(out,"P"+str(i),430+i,396)
  want=[lut[sum(v[0][j] for v in exp)] for j in range(4)]
  rows.append(dict(x=430+i,y=396,expected=exp,expected_lut=want,resolve=final,series=series,
   matches_known={q:[[v["rgba"],v["depth"]] for v in a["samples"]]==[list(e) for e in exp] for q,a in series.items()}))
 z=dict(mode=mode,scene=scene,rep=rep,adapter=adapter,resource_guard=res,rows=rows,pin=pin,commands=[l for l in (out/"trace.log").read_text().splitlines() if l.startswith(("[cmd]","[hr]","[desc]","[limit]","[fixture]"))])
 (out/"Result.json").write_text(json.dumps(z,indent=2))
 print(out.name,[a["matches_known"] for a in rows],[a["resolve"]==a["expected_lut"] for a in rows],flush=True)
 return z
obs=[]
for r in range(3):
 for mode in ("A","B","C","D","E","S"):
  obs.append(run(mode,"indexed",r,"hardware"))
 for scene in ("separate","reverse"):
  obs.append(run("S",scene,r,"hardware"))
if any(not all(k for row in z["rows"] for k in row["matches_known"].values()) for z in obs):
 for r in range(3):obs.append(run("S","indexed",r,"warp"))
(C/"FixtureResults.json").write_text(json.dumps(obs,indent=2))

