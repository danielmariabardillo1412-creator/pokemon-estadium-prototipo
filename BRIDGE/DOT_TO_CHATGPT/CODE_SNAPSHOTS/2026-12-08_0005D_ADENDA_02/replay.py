"""Replay concrete configurations declared in a public Evidence JSON."""
import json,sys
from pathlib import Path
import audit
j=json.loads(Path(sys.argv[2]).read_bytes())
assert j['species']==audit.k
for r in j['runs']:
 c=r['config']
 if c.startswith('keep:'):
  c=set(map(int,c[5:].split(','))) if c[5:] else set()
 got=audit.run(c,r['repetition'])
 assert got['tuple']==r['tuple'],(r['config'],r['repetition'],got['tuple'],r['tuple'])
print(len(j['runs']),'declared tuples verified')
