import struct,json,re,sys
from pathlib import Path
C=Path(__file__).parent
D=C/'IndexOmission'
cases={10:(6,'3_0',430,396,3,[108,98]),11:(2,'2_0',322,288,2,[76,148])}
d=int(sys.argv[1]);program,label,x,y,s,tri=cases[d]
fp=lambda n:D/n/f'{d:03}-coverage'
def point(r):
    with (r/f'{label}.samples').open('rb') as f:
        f.seek(((y*900+x)*4+s)*16)
        *c,z=struct.unpack('<4Bf2x6x',f.read(16))
    return dict(rgba=c,depth=z)
def pins(r):return json.loads((r/'Receipt.json').read_bytes())['pins']
b=fp('Full'); full=point(b); canonical=pins(b); rows={}
for t in tri:
    q={}
    for mode in ('split','cut'):
        r=fp(mode+str(t));assert pins(r)==canonical
        commands=[tuple(map(int,a)) for a in re.findall(r'\[qa-index\] epoch=(\d+) program=(\d+) skip=(\d+) tri=(\d+) idx=(\d+) count=(\d+)',(r/'scene.log').read_text())]
        assert len(commands)==4 and all(z[1:5]==(program,int(mode=='cut'),t,t*3) for z in commands)
        q[mode]=point(r)
    q['split_same_as_full']=q['split']==full
    q['cut_diff_from_split']=q['split']!=q['cut']
    rows[t]=q
out=dict(dex=d,label=label,x=x,y=y,sample=s,full=full,pins=canonical,nominees=rows,limit='One full, split and cut per point, evidence limited until replicate. No PS changes.')
(C/f'Index-{d:03}.json').write_text(json.dumps(out,indent=2))
print(full,rows)

