"""Focal range experiments. Each species uses exactly one audit DLL."""
import sys,json,random
from pathlib import Path
C=Path(__file__).parent
P=C.parent/'Stadium03C-0005C'
sys.path.insert(0,str(P))
import depth_candidate as tie
source=(P/'index_omission.py').read_text().split("nominees=",1)[0]
old=source[source.index('MARK='):]
ns={}
exec(old,ns)
MARK=ns['MARK']
PATCH=ns['PATCH'].replace('const bool cut=flag.starts_with("cut:");','const bool cut=flag.starts_with("cut:");\n                    const bool solo=flag.starts_with("only:");').replace('!cut&&!flag.starts_with','!cut&&!solo&&!flag.starts_with').replace('flag.substr(cut?4:6)','flag.substr(cut?4:(solo?5:6))').replace('if(offset)c->','if(!solo&&offset)c->').replace('if(p.count>offset+3u)c->','if(!solo&&p.count>offset+3u)c->').replace('skip=%u tri=','skip=%u solo=%u tri=').replace('unsigned(cut),(unsigned long)id','unsigned(cut),unsigned(solo),(unsigned long)id')
d=int(sys.argv[1]); program,tri,alt={10:(6,98,108),11:(2,148,76)}[d]
D=C/f'Range-{d:03}'; D.mkdir(exist_ok=True);tie.D=D
if sys.argv[2]=='build':
 original=tie.base.dll_source
 tie.base.dll_source=lambda t:tie.one(original(t),MARK,PATCH.replace('CALPROGRAM',str(program)+'u'))
 tie.build(d)
else:
 from compare_family import v
 import subprocess
 original=v.stage
 modes=['full']+[f'{mode}:{i}' for i in (tri,alt) for mode in ('split','only','cut')]
 rlist=range(5) if sys.argv[2]=='run5' else range(3)
 for r in rlist:
  order=modes.copy();random.Random(50100+d+r).shuffle(order)
  for m in order:
   name=f'Rep{r}-'+m.replace(':','-')
   if (D/name/f'{d:03}-coverage'/'Receipt.json').exists():continue
   def stage(*a,**kw):
    e=original(*a,**kw);e['PORT_HD_QA_INDEX_CONTROL']=m;return e
   v.stage=stage
   tie.run(d,name,'last')
