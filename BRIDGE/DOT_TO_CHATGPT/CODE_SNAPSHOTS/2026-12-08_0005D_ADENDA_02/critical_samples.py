"""Read the four physical samples at the focal pixel in critical variants."""
import json,struct,hashlib,sys
from pathlib import Path
C=Path(__file__).parent
k=sys.argv[1]
f=C/k/'Minimum.json'
minimum=json.loads(f.read_bytes())
lut=json.loads((C.parent/'Stadium03C-0004/FixtureEvidence.json').read_bytes())['lut_for_sweep']
rows=[]
for r in minimum['critical']:
 item=hashlib.sha256(r['config'].encode()).hexdigest()[:16]
 base=C/k/f"Run-{item}-{r['repetition']}"/f'{k}-coverage'
 label={'010':'3_0','011':'2_0'}[k]
 x,y=r['pixel']
 samplefile=base/(label+'.samples')
 with samplefile.open('rb') as h:
  h.seek((y*900+x)*64);raw=h.read(64)
 values=[dict(sample=i,rgba=list(v[:4]),depth=v[4],offset_px=list(v[5:])) for i,v in enumerate(struct.iter_unpack('<4B3f',raw))]
 sx=r['sample_index']
 assert values[sx]['rgba']==r['tuple'][:4] and values[sx]['depth']==r['tuple'][4]
 with (base/(label+'.rgba')).open('rb') as h:
  h.seek((y*900+x)*4); resolved=list(h.read(4))
 predicted=[lut[sum(v['rgba'][i] for v in values)] for i in range(4)]
 assert resolved==predicted,(resolved,predicted)
 rows.append(dict(resolve=resolved,lut_resolve=predicted,config=r['config'],rep=r['repetition'],pixel=r['pixel'],yaw_deg=r['yaw_deg'],samples=values))
(C/k/'CriticalSamples.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:
 if r['rep']==0:print(r['config'],[(v['rgba'],v['depth']) for v in r['samples']])

