from pathlib import Path
import collections,json,sys
import numpy as np
W=Path(__file__).parent
sys.path.insert(0,str(W.parent/'Stadium03C-0005B'))
from score_same_binary import read,sha,read4
loci=read(W/'Loci.json')
roots=[W/f'Run{i}'/'098-coverage' for i in range(8)]
receipts=[read(r/'Receipt.json') for r in roots]
p=receipts[0]['pins']
assert all(r['pins']==p for r in receipts)
results=[]
for j,(label,rows) in enumerate(loci.items()):
    f=[r['views'][j] for r in receipts];assert all(x['label']==label for x in f)
    for equal in ('draws','expected'):
        assert all([tuple(x.get(k) for k in ('node','mesh','primitive','material','program','count','indexed')) for x in y[equal]]==[tuple(x.get(k) for k in ('node','mesh','primitive','material','program','count','indexed')) for x in f[0][equal]] for y in f)
    a=[read4(r/f'{label}.samples',900,650) for r in roots]
    m=[np.fromfile(r/f'{label}.mrt0',dtype='<f4').reshape(-1,4) for r in roots[2:6]]
    assert all(len(q)==len(rows) for q in m)
    for i,x in enumerate(rows):
        xyz=x['y'],x['x'],x['sample']
        c=[r['rgba'][xyz].tolist() for r in a];d=[float(r['depth'][xyz]) for r in a]
        u=[q[i].tolist() for q in m];assert all(np.isfinite(q).all() for q in u)
        assert all(q[3] in (1,2,3,4) and q[2]>=0 for q in u),u
        old=(x['stock'],x['encoded'])
        results.append(dict(view=label,**x,colors=c,depths=d,mrt=u,off_matches_legacy=(c[0],c[1])==old,mrt_matches_legacy=(c[2],c[3],c[4],c[5])==old*2,
          comparison_stable=c[2]==c[4] and c[3]==c[5] and u[0]==u[2] and u[1]==u[3],same_winner=u[0][2:]==u[1][2:],
          off_repeatable=c[0]==c[6] and c[1]==c[7],both_mrt_same_uv=u[0][:2]==u[1][:2],
          off_max_delta=max(abs(v-w) for v,w in zip(c[0][:3],c[1][:3])),
          off_on_same_stock=c[0]==c[2] and c[6]==c[4],off_on_same_encoded=c[1]==c[3] and c[7]==c[5],
          all_depth_same=all(z==x['depth'] for z in d),mrt_max_delta=max(abs(v-w) for v,w in zip(c[2][:3],c[3][:3]))))
assert len(results)==38
summary={k:sum(r[k] for r in results) for k in ['off_matches_legacy','mrt_matches_legacy','comparison_stable','same_winner','all_depth_same','off_repeatable','both_mrt_same_uv','off_on_same_stock','off_on_same_encoded']}
summary['off_repeatable_changed_beyond2']=sum(r['off_repeatable'] and r['off_max_delta']>2 for r in results)
summary['off_repeatable_legacy_pair']=sum(r['off_repeatable'] and r['off_matches_legacy'] for r in results)
summary['mrt_max_delta']=max(r['mrt_max_delta'] for r in results)
summary['mrt_programs']=dict(collections.Counter(int(r['mrt'][0][3]) for r in results))
groups=collections.Counter()
for r in results:
    if r['comparison_stable'] and r['same_winner'] and r['mrt_max_delta']>2:
        groups[str(int(r['mrt'][0][3]))]+=1
summary['stable_same_winner_programs_changed_beyond2']=dict(groups)
(W/'Resultados.json').write_text(json.dumps(dict(pins=p,summary=summary,results=results),indent=2))
print(summary)


