import json
from pathlib import Path
import audit
q=Path(__file__).parent/audit.k
p=q/'Search.json'
data=json.loads(p.read_bytes())
wins=[r for r in data if r['matches_full']]
if wins:
 best=min(wins,key=lambda r:len(r['config'][5:].split(',')))
 keep=set(map(int,best['config'][5:].split(',')))
 rows=[audit.run(keep,i) for i in range(3)]
 if len({tuple(r['tuple']) for r in rows})>1:rows.extend(audit.run(keep,i) for i in range(3,5))
 (q/'BestAttempt.json').write_text(json.dumps(dict(size=len(keep),retained=sorted(keep),repeats=rows,stable=all(r['matches_full'] for r in rows),not_minimum=True),indent=2)+'\n')
