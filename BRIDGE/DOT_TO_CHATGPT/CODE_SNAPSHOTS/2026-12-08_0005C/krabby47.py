import json,sys
from pathlib import Path
C=Path(__file__).parent
B=C.parent/'Stadium03C-0005B'
A=C.parent/'Stadium03C-0004'
sys.path[:0]=[str(A)]
from compare_reference_0004 import read4,sha,rgb,np
inp=lambda p:json.loads(p.read_bytes())
label='1_0'; iref=4
mat=inp(A/'098-MaterialMetrics.json')[1]
idfile=A/'Id4/098-coverage'/f'{label}.samples'
assert sha(idfile)==mat['id_buffer_sha256']
m=read4(idfile,900,650); ids=m['rgba'][:,:,:,0]
eligible=(ids==1)&(m['rgba'][:,:,:,3]==255)
stages=[]
for run in ('A1','A2','A3','B','B2'):
 p=B/run/'098-coverage'/f'{label}.samples'
 assert sha(p)==inp(B/'KrabbyReplicates.json')[1]['sample_hashes'][run]
 a=read4(p,900,650)
 eligible&=(a['depth']==m['depth'])&(a['rgba'][:,:,:,3]==255)
 stages.append(a['rgba'][:,:,:,:3].copy())
eligible&=(stages[0]==stages[1]).all(axis=-1)&(stages[0]==stages[2]).all(axis=-1)&(stages[3]==stages[4]).all(axis=-1)
ref=[]
for s in range(4):
 p=A/'Ref-098'/f'{label}-{s}.float'
 r=inp(A/'Ref-098/Reference.json')[iref+s]
 assert sha(p)==r['sha256']
 a=np.memmap(p,mode='r',dtype='<f4',shape=(650,900,4))[::-1]
 eligible[:,:,s]&=a[:,:,3]>.99999
 ref.append(rgb(a[:,:,:3]/np.maximum(a[:,:,3,None],1e-6)))
ref=np.stack(ref,axis=2)
ex=np.abs(stages[3].astype('i2')-ref.astype('i2')).max(axis=3)
rows=[]
for y,x,s in np.argwhere(eligible&(ex>2)):
 ym,xm,sm=map(int,(y,x,s)); px=m['rgba'][y,x,s]
 rows.append(dict(x=xm,y=ym,sample=sm,nominal_tri=int(px[1])+256*int(px[2]),stock=stages[0][y,x,s].tolist(),encoded=stages[3][y,x,s].tolist(),ref=ref[y,x,s].tolist(),max_delta=int(ex[y,x,s]),adjacent_programs=ids[y,x,:].tolist(),depth=float(m['depth'][y,x,s])))
assert len(rows)==19 and int(eligible.sum())==2307
(C/'Krabby47-Body00.json').write_text(json.dumps(dict(label=label,population=int(eligible.sum()),fails=sorted(rows,key=lambda a:-a['max_delta'])),indent=2))

