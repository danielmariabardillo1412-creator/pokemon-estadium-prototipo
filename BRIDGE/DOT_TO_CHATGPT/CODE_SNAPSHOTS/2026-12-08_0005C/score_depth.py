import sys,json
import numpy as np
from pathlib import Path
C=Path(__file__).parent
D=C/'DepthCandidate'
sys.path.insert(0,str(C.parent/'Stadium03C-0005B'))
from score_same_binary import read4,read,sha,stats,views
from compare_reference_0004 import erode
from PIL import Image
def run(d):
    roots=[D/f'Run{i}'/f'{d:03}-coverage' for i in range(4)]
    receipts=[read(r/'Receipt.json') for r in roots]
    assert all(r['pins']==receipts[0]['pins'] for r in receipts)
    rows=[]
    lut=np.asarray(read(C.parent/'Stadium03C-0004'/'FixtureEvidence.json')['lut_for_sweep'],dtype='u1')
    for j,(f,base,m,alpha,ref) in enumerate(views(d)):
        label=f['label'];q=[read4(r/f'{label}.samples',900,650) for r in roots]
        col=[a['rgba'] for a in q]
        opaque=alpha>.99999
        coverage=[x[:,:,:,3]==255 for x in col]
        same=(col[0]==col[2]).all(axis=-1)&(col[1]==col[3]).all(axis=-1)
        stable=same&opaque&np.logical_and.reduce(coverage)
        eq_depth=q[0]['depth']==q[1]['depth']
        delta=np.abs(col[0][:,:,:,:3].astype('i2')-col[1][:,:,:,:3].astype('i2')).max(axis=3)
        ordinary=np.logical_and.reduce([opaque,*coverage])
        comp={}
        for i,k in enumerate(('last','first','last_repeat','first_repeat')):
            samples=[stats(col[i][:,:,sid,:3],ref[:,:,sid,:3],erode(ordinary[:,:,sid])) for sid in range(4)]
            target=lut[np.where(opaque[:,:,:,None],ref,np.array([19,23,31],dtype='u1')).sum(axis=2)]
            resolved=np.fromfile(roots[i]/f'{label}.rgba',dtype='u1').reshape(650,900,4)
            comp[k]=dict(sample=[r['within_2'] for r in samples],count=[r['count'] for r in samples],resolved=stats(resolved[:,:,:3],target,erode(ordinary.all(axis=2)))['within_2'],alpha_disagreement=[int((z!=opaque).sum()) for z in [coverage[i]]])
        points={(10,'3_0'):(430,396,3),(11,'2_0'):(322,288,2),(98,'1_0'):(0,0,0)}
        focal={}
        if (d,label) in points and d!=98:
            x,y,s=points[d,label]; focal=dict(x=x,y=y,sample=s,rgb=[a[y,x,s].tolist() for a in col],ref=ref[y,x,s].tolist(),depth=[float(a['depth'][y,x,s]) for a in q])
        rows.append(dict(label=label,yaw=f['yaw'],stable=int(stable.sum()),stable_equal_depth=int((stable&eq_depth).sum()),
            stable_equal_depth_ab_gt2=int((stable&eq_depth&(delta>2)).sum()),
            stable_different_depth_ab_gt2=int((stable&~eq_depth&(delta>2)).sum()),
            coverage_ab_changes=int((coverage[0]!=coverage[1]).sum()),comparisons=comp,focal=focal))
        print(d,label,comp['last']['resolved'],comp['first']['resolved'],focal,flush=True)
    (D/f'Metrics-{d:03}.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':run(int(sys.argv[1]))

