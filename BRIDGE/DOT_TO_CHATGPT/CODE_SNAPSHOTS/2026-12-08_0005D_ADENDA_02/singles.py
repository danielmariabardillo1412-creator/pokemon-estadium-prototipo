"""Diagnostic-only overlays: each retained primitive in isolation."""
import json,sys
from pathlib import Path
C=Path(__file__).parent
import audit
done=C/audit.k/'Minimum.json'
v=json.loads(done.read_bytes())
assert v['one_minimal']
out=[]
for i in v['retained']:
 for rep in range(3):out.append(audit.run({i},rep))
(C/audit.k/'Singles.json').write_text(json.dumps(out,indent=2)+'\n')
