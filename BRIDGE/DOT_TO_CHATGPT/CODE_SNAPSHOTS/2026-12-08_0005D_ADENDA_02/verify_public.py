"""Verify the public Adenda 02 allowlist, byte hashes and focal tuples."""
import hashlib,json,sys
from pathlib import Path
w=Path(sys.argv[1])
logs=w/'BRIDGE/DOT_TO_CHATGPT/LOGS/2026-12-08_0005D_ADENDA_02'
code=w/'BRIDGE/DOT_TO_CHATGPT/CODE_SNAPSHOTS/2026-12-08_0005D_ADENDA_02'
manifest=json.loads((code/'MANIFEST.json').read_bytes())
for name,q in manifest['files'].items():
 p=w/name
 before=p.read_bytes()
 assert hashlib.sha256(before).hexdigest()==q['sha256'] and len(before)==q['bytes'],name
for k,count,expected in [('010',696,[204,198,120,255,0.9951275587081909,255]),('011',346,[211,219,197,255,0.9956979155540466,255])]:
 z=json.loads((logs/f'{k}-Evidence.json').read_bytes())
 if 'minimum' in z and z['minimum']['one_minimal']:
  final=set(z['minimum']['retained'])
  groups={}
  for a in z['minimum']['critical']:
   groups.setdefault(frozenset(a['retained']),[]).append(a)
  assert set(groups)=={frozenset(final),*(frozenset(final-{t}) for t in final)}
  for mask,rows in groups.items():
   assert len(rows)>=3 and rows[0]['matches_full']==(mask==final)
   assert all(r['matches_full']==(r['tuple']==expected) for r in rows)
 if z.get('controls',{}).get('passes'):
  controls=z['controls']['results']
  p={v['config'] for v in controls}
  assert len(p)==4
  for x in p:
   rows=[a for a in controls if a['config']==x]
   assert len(rows)>=3 and len(set(tuple(a['tuple']) for a in rows))==1
   if x in ('original','clone'):assert rows[0]['tuple']==expected
 for r in z['runs']:
  assert r['species']==k
  assert set(r['retained']).isdisjoint(r['excluded'])
  assert sorted(r['retained']+r['excluded'])==list(range(count))
  assert len(r['buffers'])==4
  assert r['matches_full']==(r['tuple']==expected)
  for b in r['buffers']:
   assert [int(b[v]) for v in ('calls','side','first','count','base','offset','format')]==[1,0,0,count*3,0,0,42]
   assert b['distinct_handle']==(r['config']!='original')
 print(k,len(z['runs']),'executions verified')
print(len(manifest['files']),'public files verified')
