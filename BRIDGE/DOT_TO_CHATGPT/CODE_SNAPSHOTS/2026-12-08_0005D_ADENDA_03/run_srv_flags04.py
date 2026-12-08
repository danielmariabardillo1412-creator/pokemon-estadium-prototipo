"""Compare flag effects with A first (no direct read or resolve before clone)."""
from run_a04 import C,read,minimum,sha
import run_a04 as a
import json
results=[]
for variant in ("Color","Depth","Direct"):
 a.exe=C/f"Host{variant}/audit.exe"
 a.pins=read(C/f"Host{variant}/Pin.json")
 assert sha(a.exe)==a.pins["new_host"]
 a.output_suffix=f"-Flags-{variant}"
 for rep in range(3):
  for flag in (minimum[10],"original"):
   r=a.run(10,"A",flag,rep)
   results.append(dict(r,flag_variant=variant,reading_scope="Clone first; original not read directly."))
(C/"Flags-010-Results.json").write_text(json.dumps(results,indent=2))
# Targeted 011 A/E (already approved scope); use the one factor which actually shifted 010 from historic.
choose=next((v for v in ("Color","Depth") if all(not r["matches_historical"]["pre"] for r in results if r["flag_variant"]==v)),None)
if choose is None:choose="Direct"
a.exe=C/f"Host{choose}/audit.exe"
a.pins=read(C/f"Host{choose}/Pin.json")
assert sha(a.exe)==a.pins["new_host"]
a.output_suffix=f"-Flags-{choose}"
results=[]
for rep in range(3):
 for flag in ("original",minimum[11]):
  for mode in ("A","E"):
   results.append(dict(a.run(11,mode,flag,rep),flag_variant=choose))
(C/"Flags-011-Results.json").write_text(json.dumps(results,indent=2))
