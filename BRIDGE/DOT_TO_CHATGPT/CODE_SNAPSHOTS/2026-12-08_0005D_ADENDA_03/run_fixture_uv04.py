import os,json,subprocess
from run_a04 import C,lut,ready,read_planes,sha,read
exe=C/"FixtureUV/audit.exe"
pin=read(C/"FixtureUV/Pin.json");assert sha(exe)==pin["host"]
pos=[(3,1),(7,3),(1,5),(5,7)]
def expect(i):
 if i==0:return [([10+s*30,20+s*40,30+s*50,255],.125+.125*s) for s in range(4)]
 roles=[0,1,1 if i==3 else 0,None if i==2 else 2]
 depth=[.5,.5 if i==3 else .75,.5,1. if i==2 else .25]
 return [([19,23,31,0] if j is None else [32+21*pos[s][0],14+9*(pos[s][1]+8*j),11+61*j,255],depth[s]) for s,j in enumerate(roles)]
allrows=[]
for r in range(3):
 out=C/f"FixtureUV-S-{r}"
 if (out/"Result.json").exists():allrows.append(read(out/"Result.json"));continue
 res=ready();out.mkdir()
 with (out/"trace.log").open("xb") as h:
  subprocess.run([str(exe),"--fixture",str(out),"S","indexed","hardware"],env=dict(os.environ,PATH="F:/StadionLab/msys64/clang64/bin"+os.pathsep+os.environ["PATH"]),stdout=h,stderr=subprocess.STDOUT,check=True,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
 rows=[]
 for i in range(4):
  exp=expect(i)
  series,final=read_planes(out,"P"+str(i),430+i,396)
  want=[lut[sum(v[0][j] for v in exp)] for j in range(4)]
  rows.append(dict(x=430+i,y=396,expected=exp,expected_lut=want,resolve=final,series=series,
   matches_known={q:[[v["rgba"],v["depth"]] for v in a["samples"]]==[list(e) for e in exp] for q,a in series.items()}))
 z=dict(mode="S",scene="EvaluateAttributeAtSample plus procedural texel load",rep=r,resource_guard=res,rows=rows,pin=pin,commands=[l for l in (out/"trace.log").read_text().splitlines() if l.startswith(("[cmd]","[hr]","[desc]","[limit]","[fixture]"))])
 (out/"Result.json").write_text(json.dumps(z,indent=2))
 print(r,[(e["matches_known"],e["resolve"]==e["expected_lut"]) for e in rows],flush=True)
 allrows.append(z)
(C/"FixtureUV-Results.json").write_text(json.dumps(allrows,indent=2))
