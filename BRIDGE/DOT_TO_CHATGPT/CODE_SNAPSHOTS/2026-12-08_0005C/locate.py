import sys
from pathlib import Path
C=Path(__file__).parent
sys.path.insert(0,str(C.parent/'Stadium03C-0005B'))
from score_same_binary import *
def main():
    report={}
    for f,base,m,alpha,ref in views(98):
        label=f['label']
        names=['A1','A2','A3','B','B2']
        runs=[read4(W/n/'098-coverage'/f'{label}.samples',900,650) for n in names]
        ids=m['rgba'][:,:,:,0]
        c=np.stack([r['rgba'] for r in runs])
        ok=(alpha>.99999)&(m['rgba'][:,:,:,3]==255)&(ids!=1)
        for i,r in enumerate(runs):ok&=(r['depth']==m['depth'])&(c[i,:,:,:,3]==255)
        ok&=(c[0]==c[1]).all(axis=-1)&(c[0]==c[2]).all(axis=-1)&(c[3]==c[4]).all(axis=-1)
        delta=np.abs(c[0,:,:,:,:3].astype(np.int16)-c[3,:,:,:,:3].astype(np.int16)).max(axis=-1)
        hits=np.argwhere(ok&(delta>2))
        report[label]=[dict(x=int(x),y=int(y),sample=int(s),yaw=f['yaw'],nominal_program=int(ids[y,x,s]),
           stock=c[0,y,x,s].tolist(),encoded=c[3,y,x,s].tolist(),depth=float(m['depth'][y,x,s]),max_delta=int(delta[y,x,s])) for y,x,s in hits]
    assert [len(v) for v in report.values()]==[0,7,17,14],report.keys()
    (C/'Loci.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()

