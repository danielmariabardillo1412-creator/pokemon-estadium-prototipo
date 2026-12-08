"""Audit published numeric 0005C evidence without DX11, models or third-party assets."""
import hashlib,json,sys
from pathlib import Path
L=Path(sys.argv[1])
M=json.loads((L/'MANIFEST.json').read_bytes())
root=L.parents[3]
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
for r in M['files']:
    p=root/r['path']; assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],p
runs=sorted((L/'RUNS').glob('*/*/Run.json'))
assert len(runs)==34
for rp in runs:
    run=read(rp); r=read(rp.parent/'Receipt.json')
    assert len(r['views'])==4 and r['pins']==run['executable_and_input_pins']
    assert [a['yaw'] for a in r['views']]==[0,47,135,180]
    for v in r['views']:
        k=v['label']; assert len(v['draws'])=={10:6,11:2,98:4}[r['dex']]
        assert v['rgba_sha256']==run['private_artifacts'][k][k+'.rgba']['sha256']
    assert r['log_sha256']==run['original_scene_sha256']
for d in (10,11,98):
    a=read(L/f'Metrics-{d:03}.json')
    assert len(a)==4 and all(len(m['sample'])==4 for v in a for m in v['comparisons'].values())
    assert any(min(polity['sample'])<.995 for v in a for polity in [v['comparisons']['first']])
for d,n,other in ((10,98,108),(11,148,76)):
    p=read(L/f'Index-{d:03}.json'); n=str(n); other=str(other)
    a=p['nominees']; assert a[n]['split']==p['full']==a[other]['split']==a[other]['cut']
    assert a[n]['cut']['depth']>p['full']['depth']
a=read(L/'Resultados.json'); assert len(a['results'])==38
assert all(r['comparison_stable'] and r['same_winner'] and r['mrt_max_delta']==0 and r['mrt'][0][3]==2 for r in a['results'])
assert sum(r['mrt_matches_legacy'] for r in a['results'])==0
b=read(L/'Body00At47-Results.json')
assert len(b['rows'])==19
err=lambda p,i:max(abs(a-c) for a,c in zip(p['ref'],p['test'][i]['rgba'][:3]))
assert sum(err(r,0)<=2 for r in b['rows'])==10 and sum(err(r,1)<=2 for r in b['rows'])==18
assert max(err(r,1) for r in b['rows'])==14
assert all(r['repeatable'] and r['same_winner'] and r['test'][0]['uv']==r['test'][1]['uv'] for r in b['rows'])
assert sum(r['legacy_pair'] for r in b['rows'])==1
print(f"OK: {len(M['files'])} archivos contrastados; 34 ejecuciones, 136 vistas; 38 muestras Body01 y 19 Body00; pruebas de rango 010/011.")

