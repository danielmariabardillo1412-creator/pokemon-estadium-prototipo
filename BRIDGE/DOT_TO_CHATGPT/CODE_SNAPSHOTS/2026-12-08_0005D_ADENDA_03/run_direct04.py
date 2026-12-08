import json
from run_a04 import C,read,minimum
import run_a04 as a
a.exe=C/"HostDirect/audit.exe"
a.pins=read(C/"HostDirect/Pin.json")
assert a.sha(a.exe)==a.pins["new_host"]
# Preserve same constructor/binding except the explicitly added SHADER_RESOURCE flags.
a.output_suffix="-Direct"
results=[]
for flag in (minimum[10],"original"):
 for rep in range(3):
  results.append(a.run(10,"D",flag,rep))
(C/"Direct-Results.json").write_text(json.dumps(results,indent=2))
