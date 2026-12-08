"""Reuse the bit-identical Krabby MRT DLL with new focal coordinates only."""
import json,shutil,sys
from pathlib import Path
C=Path(__file__).parent
import probe
from focal_probe import sha,read
Q=C/'Body00At47'
def prepare():
    Q.mkdir()
    loci=read(C/'Krabby47-Body00.json')
    (Q/'Loci.json').write_text(json.dumps({f'{i}_0':loci['fails'] if i==1 else [] for i in range(4)}))
    shutil.copytree(C/'Binary',Q/'Binary')
    assert sha(Q/'Binary/audit.dll')==sha(C/'Binary/audit.dll')==read(C/'Binary/Pin.json')['dll']
    probe.C=Q
    probe.build_host()
def run():
    probe.C=Q
    for i,k in enumerate(['stock','encoded','stock','encoded']):probe.run(f'Run{i}',k,True)
def score():
    import struct,collections
    rows=read(Q/'Loci.json')['1_0']; roots=[Q/f'Run{i}/098-coverage' for i in range(4)]
    pins=[read(r/'Receipt.json')['pins'] for r in roots]
    assert all(pins[0]==p for p in pins) and pins[0]['dll']==read(C/'Binary/Pin.json')['dll']
    arr=[list(struct.iter_unpack('<4f',(r/'1_0.mrt0').read_bytes())) for r in roots]
    assert all(len(a)==len(rows) for a in arr)
    for i,row in enumerate(rows):
        offset=((row['y']*900+row['x'])*4+row['sample'])*16
        s=[]
        for r in roots:
            with (r/'1_0.samples').open('rb') as f:
                f.seek(offset);s.append(struct.unpack('<4Bf2f',f.read(16))[:5])
        row['test']=[dict(uv=a[i][:2],tri=int(a[i][2]),prog=int(a[i][3]),rgba=b[:4],depth=b[4]) for a,b in zip(arr,s)]
        a,b,c,d=row['test']
        row['repeatable']=a==c and b==d
        row['same_winner']=a['tri']==b['tri'] and a['prog']==b['prog']
        row['legacy_pair']=list(a['rgba'][:3])==row['stock'] and list(b['rgba'][:3])==row['encoded']
    group=collections.Counter(tuple((q['prog'],q['tri']) for q in r['test'][:2]) for r in rows)
    out=dict(pins=pins[0],population=len(rows),repeatable=sum(r['repeatable'] for r in rows),
             legacy_pair=sum(r['legacy_pair'] for r in rows),same_winner=sum(r['same_winner'] for r in rows),
             groups={str(k):v for k,v in group.items()},rows=rows)
    (Q/'Results.json').write_text(json.dumps(out,indent=2))
    print({k:v for k,v in out.items() if k not in ('rows','pins')})
if __name__=='__main__': {'build':prepare,'run':run,'score':score}[sys.argv[1]]()

